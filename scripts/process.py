import os
import re
import csv
import shutil
import requests

GISTEMP_URL = 'https://data.giss.nasa.gov/gistemp/tabledata_v4/GLB.Ts+dSST.csv'
HADCRUT_HOME = 'https://www.metoffice.gov.uk/hadobs/hadcrut5/'
HADCRUT_FILE = HADCRUT_HOME + 'data/{v}/analysis/diagnostics/{v}.analysis.summary_series.global.{period}.csv'

data = 'data/'
tmp = 'tmp/'

annual_gistemp = 'annual_gistemp.csv'
monthly_gistemp = 'monthly_gistemp.csv'
monthly_gcag = 'monthly_gcag.csv'
annual_gcag = 'annual_gcag.csv'

headers = {
    'User-Agent': 'datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)'}

def merge_csv_sorted(data1, data2, filename):
    """
        Merges two CSV files and sorts the data by year
    """
    merged_data = []
    with open(data1, 'r') as csv1, open(data2, 'r') as csv2:
        csv1_reader = csv.reader(csv1)
        csv2_reader = csv.reader(csv2)
        header = next(csv1_reader)
        # Skip the header of the second file since we already got it from the first file
        next(csv2_reader)
        merged_data.extend(csv1_reader)
        merged_data.extend(csv2_reader)
    merged_data.sort(key=lambda x: x[1])
    with open(os.path.join(data, filename), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(header)
        w.writerows(merged_data)

def round_to_4(value):
    return round(float(value), 4)

def convert_gcag_to_csv(gcagDictMonthly, gcagDictAnnual):
    """
        Converts the gcag data to CSV format
    """
    source = 'GCAG'
    dict_temp_annual = {'Source': [], 'Year': [], 'Mean': []}
    dict_temp_monthly = {'Source': [], 'Year': [], 'Mean': []}
    for elem in gcagDictAnnual:
        dict_temp_annual['Source'].append(source)
        dict_temp_annual['Year'].append(elem[0])
        dict_temp_annual['Mean'].append(round_to_4(elem[1]))
    for elem in gcagDictMonthly:
        dict_temp_monthly['Source'].append(source)
        dict_temp_monthly['Year'].append(elem[0])
        dict_temp_monthly['Mean'].append(round_to_4(elem[1]))

    for csv_files, dataset in zip(['annual_gcag.csv', 'monthly_gcag.csv'], [dict_temp_annual, dict_temp_monthly]):
        with open(os.path.join(tmp, csv_files), "w", newline="\n") as f:
            w = csv.DictWriter(f, fieldnames=dataset.keys())
            w.writeheader()
            for row in zip(*dataset.values()):
                w.writerow(dict(zip(dataset.keys(), row)))

def convert_gistemp_to_csv(gistempDict):
    """
        Converts the GISTEMP data to CSV format
    """
    source = 'GISTEMP'
    dict_temp_annual = {'Source': [], 'Year': [], 'Mean': []}
    dict_temp_monthly = {'Source': [], 'Year': [], 'Mean': []}
    for elem in gistempDict:
        # The current year's row has '***' for months not yet published: keep
        # its published months, but give it no annual mean until it is complete.
        partial = any('***' in s for s in elem[1:13])
        if not partial:
            dict_temp_annual['Source'].append(source)
            dict_temp_annual['Year'].append(elem[0])
            annual_mean = round_to_4(sum([float(s) for s in elem[1:13]]) / 12)
            dict_temp_annual['Mean'].append(annual_mean)

        # Monthly_parsing
        for month, value in enumerate(elem[1:13], start=1):
            if '***' in value:
                break
            dict_temp_monthly['Source'].append(source)
            dict_temp_monthly['Year'].append(elem[0] + '-' + str(month).zfill(2))
            dict_temp_monthly['Mean'].append(float(value))
        if partial:
            break

    for csv_files, dataset in zip(['annual_gistemp.csv', 'monthly_gistemp.csv'], [dict_temp_annual, dict_temp_monthly]):
        with open(os.path.join(tmp, csv_files), "w", newline="\n") as f:
            w = csv.DictWriter(f, fieldnames=dataset.keys())
            w.writeheader()
            for row in zip(*dataset.values()):
                w.writerow(dict(zip(dataset.keys(), row)))

def current_hadcrut_version():
    """
        The Met Office puts each release in its own folder and stops updating the old one,
        so read the current version from the project page instead of fixing it here.
    """
    page = requests.get(HADCRUT_HOME, headers=headers, timeout=60)
    page.raise_for_status()
    versions = set(re.findall(r'href="data/(HadCRUT\.5[.\d]*\d)/download\.html"', page.text))
    if len(versions) != 1:
        raise ValueError(f'Expected one current HadCRUT5 version, found {sorted(versions)}')
    return versions.pop()

def process_csv(url):
    """
        Fetches and processes the CSV data from the URL
    """
    try:
        with requests.Session() as s:
            download = s.get(url, headers=headers, timeout=60)
            download.raise_for_status()
            decoded_content = download.content.decode('utf-8')

            cr = csv.reader(decoded_content.splitlines(), delimiter=',')

            my_list = list(cr)

            return my_list
    except requests.exceptions.RequestException as e:
        print(f"Error message: {e}")
        raise

def process_gistemp():
    if not os.path.exists(tmp):
        os.makedirs(tmp)

    #Step 1: Fetch and process the GISTEMP data from the URL
    print('Step 1: Fetching and processing GISTEMP data...')
    temp_data = process_csv(GISTEMP_URL)

    # Step 2: Extract the first 13 elements of each list and remove unnecessary headers
    print('Step 2: Extracting relevant data...')
    processed_data = [elem[:13] for elem in temp_data if len(elem) > 12][1:]

    # Step 3: Convert the processed data to CSV format
    print('Step 3: Converting processed data to CSV format...')
    convert_gistemp_to_csv(processed_data)

    print('GISTEMP data processing and conversion complete!')

    #Step 4: Fetch and process the HADCRUT data from the URL
    print('Step 4: Fetching and processing HADCRUT data...')
    version = current_hadcrut_version()
    print('Current version:', version)
    gcag_monthly = process_csv(HADCRUT_FILE.format(v=version, period='monthly'))
    gcag_annual = process_csv(HADCRUT_FILE.format(v=version, period='annual'))

    # Step 5: Extract the first 2 elements of each list and remove unnecessary headers
    print('Step 5: Extracting relevant data...')
    processed_gcag_monthly = [elem[:2] for elem in gcag_monthly if len(elem) > 2][1:]
    processed_gcag_annual = [elem[:2] for elem in gcag_annual if len(elem) > 2][1:]

    # The source gives the current year a mean of the months so far: leave it out until December is in.
    complete = {elem[0][:4] for elem in processed_gcag_monthly if elem[0].endswith('-12')}
    processed_gcag_annual = [elem for elem in processed_gcag_annual if elem[0] in complete]

    # Step 6: Convert the processed data to CSV format
    print('Step 6: Converting processed data to CSV format...')
    convert_gcag_to_csv(processed_gcag_monthly, processed_gcag_annual)

    print('GISTEMP data processing and conversion complete!')

    # Step 7: Merge the GISTEMP and HADCRUT data into a single CSV file
    print('Step 7: Merging GISTEMP and HADCRUT data...')
    merge_csv_sorted(os.path.join(tmp, annual_gistemp), os.path.join(tmp, annual_gcag), 'annual.csv')
    merge_csv_sorted(os.path.join(tmp, monthly_gistemp), os.path.join(tmp, monthly_gcag), 'monthly.csv')

    print('Data merging complete!')

    # Step 8: Remove unnecessary files
    print('Step 8: Removing unnecessary files...')
    shutil.rmtree(tmp)


if __name__ == '__main__':
    process_gistemp()
