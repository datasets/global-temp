<a className="gh-badge" href="https://datahub.io/core/global-temp"><img src="https://badgen.net/badge/icon/View%20on%20datahub.io/orange?icon=https://datahub.io/datahub-cube-badge-icon.svg&label&scale=1.25" alt="badge" /></a>

2024 was the hottest full year on record, 1.55°C above the 1850–1900 average on HadCRUT5 and 1.28°C above 1951–1980 on NASA's GISTEMP; 2025 was a little cooler. 2026 is on course to beat 2024 on NASA's figures: January to November averaged about 1.31°C. Monthly and annual global surface temperature anomalies in degrees Celsius from NASA GISTEMP and the Met Office HadCRUT5 analysis. GISTEMP starts in 1880; HadCRUT5 starts in 1850.

## Stories from this data

- [Arctic sea ice: the 20 lowest summers are the last 20](https://datahub.io/blog/arctic-sea-ice): Every summer since 2007 has left less sea ice in the Arctic than any summer in the satellite records before then. In 2026 it shrank to 4.60 million km², tied for 10th lowest.

## Data

`data/monthly.csv` and `data/annual.csv` contain `Source`, `Year` and `Mean`. Monthly dates use `YYYY-MM`; annual dates use `YYYY`. `Mean` is a temperature anomaly, not an absolute temperature.

- `GISTEMP`: NASA's Global Land-Ocean Temperature Index, relative to the 1951–1980 average. See the [NASA GISTEMP FAQ](https://data.giss.nasa.gov/gistemp/faq/).
- `GCAG`: a legacy code retained in the CSVs for compatibility. The updater downloads the analysis summary series of the Met Office's current HadCRUT5 version (HadCRUT.5.2.0.0 in December 2026), relative to 1961–1990. It does not download NOAA Climate at a Glance. See the [HadCRUT5 download documentation](https://www.metoffice.gov.uk/hadobs/hadcrut5/data/HadCRUT.5.2.0.0/download.html).

The two sources use different reference periods. Do not compare their anomaly levels as if their zero points were the same, or describe either as warming since pre-industrial times without an explicit baseline conversion. No such conversion is applied here. Each source has its own chart, labelled with its reference period.

The updater rounds HadCRUT5 anomalies to four decimal places. For GISTEMP it retains monthly values from the source CSV and calculates annual values as the arithmetic mean of the twelve monthly values, rounded to four decimal places; it does not copy NASA's published annual column. `data/annual.csv` holds complete years only: the current year is left out for both sources until December is published. All existing calculations and CSV labels are retained.

### Sources

- [NASA GISTEMP](https://data.giss.nasa.gov/gistemp/), [source CSV](https://data.giss.nasa.gov/gistemp/tabledata_v4/GLB.Ts+dSST.csv).
- [HadCRUT5, Met Office Hadley Centre and Climatic Research Unit, University of East Anglia](https://www.metoffice.gov.uk/hadobs/hadcrut5/). The updater reads the current version from this page.

## Preparation

### Requirements

Python 3 is required for data preparation.

### Processing

#### Locally
Run the following script from this directory to download and process the data:

```bash
make data
```

#### Automated Workflow
Updated monthly by `.github/workflows/actions.yml`. The shared DataPressr data gate checks the downloaded data before any refresh is committed.


The current GISTEMP source CSV supplies decimal Celsius anomalies, which the updater reads directly. The updater does not rewrite package metadata.

A HadCRUT4 processing script is available but not run by default.

### Resources

The processed data are output to `./data`.

## License

### CC BY 4.0

This Data Package is licensed under the [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/) licence.

The HadCRUT5 data is © British Crown Copyright, Met Office, provided under the [Open Government Licence v3](http://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/), which requires the following acknowledgement when the data are used:

> HadCRUT.5.2.0.0 data were obtained from http://www.metoffice.gov.uk/hadobs/hadcrut5 and are © British Crown Copyright, Met Office, provided under an Open Government Licence, http://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/

NASA GISTEMP data is a US Government work and is in the public domain.

## References

1. Morice, C. P., Kennedy, J. J., Rayner, N. A., Winn, J. P., Hogan, E., Killick, R. E., et al. (2021). An updated assessment of near-surface temperature change from 1850: the HadCRUT5 data set. *Journal of Geophysical Research: Atmospheres*, 126, e2019JD032361. [https://doi.org/10.1029/2019JD032361](https://doi.org/10.1029/2019JD032361)

2. GISTEMP Team. (2024). GISS Surface Temperature Analysis (GISTEMP), version 4. NASA Goddard Institute for Space Studies. Dataset accessed 20YY-MM-DD at [https://data.giss.nasa.gov/gistemp/](https://data.giss.nasa.gov/gistemp/).

3. Lenssen, N., Schmidt, G. A., Hendrickson, M., Jacobs, P., Menne, M., & Ruedy, R. (2024). A GISTEMPv4 observational uncertainty ensemble. *Journal of Geophysical Research: Atmospheres*, 129(17), e2023JD040179. [https://doi.org/10.1029/2023JD040179](https://doi.org/10.1029/2023JD040179).

### Notes

The upstream datasets do not impose any specific restrictions on using these data in a public or commercial product:

* [GHCN-N](http://www.esrl.noaa.gov/psd/data/gridded/data.ghcncams.html)
* [ERSST](http://www.esrl.noaa.gov/psd/data/gridded/data.noaa.ersst.html)
* [ICOADS](http://icoads.noaa.gov/data.icoads.html)

[gistemp]: https://data.giss.nasa.gov/gistemp/
[gcag]: https://www.metoffice.gov.uk/hadobs/hadcrut5/
[hadcrut5]: https://www.metoffice.gov.uk/hadobs/hadcrut5/index.html
[ghcn-m]: https://www.ncei.noaa.gov/data/global-historical-climatology-network-monthly/
[ersst]: https://www.ncei.noaa.gov/products/extended-reconstructed-sst
[icoads]: http://icoads.noaa.gov/
