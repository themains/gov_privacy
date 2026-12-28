## Privacy on Government Websites

How common are third-party cookies, trackers, key loggers, etc. on government websites? By pairing data from gov directory with Blacklight by The Markup and WhoTracksMe, we answer that question.


### What the Blacklight scans cover

Each percentage uses one observation per successful scan linked to a listing.
Common Crawl can include several pages on the same host. A page with no usable
scan contributes to neither the numerator nor the denominator.

| Source | Distinct listed addresses | Archived files | Successful scans linked | At least one ad tracker |
| --- | ---: | ---: | ---: | ---: |
| US government | 12,047 | 7,790 | 7,790 | 5,587 (71.7%) |
| Indian government | 3,962 | 2,617 | 2,475 | 705 (28.5%) |
| Govdirectory | 10,348 | 3,877 | 3,877 | 949 (24.5%) |
| Common Crawl | 15,638 | 10,366 | 9,057 | 4,183 (46.2%) |

For the US list, 4,257 names lack a scan. If none or all of those names
had trackers, the share across the full list would range from 46.4% to 81.7%.

The Google Analytics Remarketing row counts detections of the remarketing
audiences feature. The 51 US detections (0.7%) tell us how often Blacklight
detected this feature. Ordinary Analytics use is unknown. Only ad trackers
and third-party cookies are counts. The other five tests return yes or no,
so the column for two or more detections shows a dash.

### Reproducing the tables

Run `python scripts/blacklight.py` from the repository root with pandas installed
and the four JSON directories in `data/` checked out. This rebuilds the
[18 tables](tables/) offline. The [summary notebook](scripts/summ_us_in_gdir_cc_domains.ipynb)
uses the same code. Run `python -m unittest discover -s tests` to check the joins
and measures.

The join uses the requested URL (`uri_ins`) before redirects. Filenames lose
the distinction between slashes and underscores. We follow the collector by
lowercasing the entire address and removing trailing slashes, and ignore HTTP
versus HTTPS because it retries over HTTP. This identifies the request the
collector made. Some servers treat case or a trailing slash as significant,
so the page reached can differ from the URL as originally listed. Repeated
listings count once and supply the first listing's metadata. We check for
conflicting countries and require a distinct listed address for every
successful scan.

### Data

* [US Gov. Website Data](https://github.com/cisagov/dotgov-data/blob/main/current-full.csv)
* [Gov. Directory](https://www.govdirectory.org/)
* [Indian Gov. Website Data](https://igod.gov.in/sectors)

### Scripts

* [Combine Gov. Directory](scripts/combine_govdirectory.ipynb)
* [Scrape Blacklight Data Using Scrapy](scripts/privacy_scraper)
* [Scrape Whotracksme Data](scripts/get_whotracksme_privacy_data.py)
* [Combine And Analyze](scripts/combine_analyze.ipynb)

## 🔗 Adjacent Repositories

- [themains/private_blacklight](https://github.com/themains/private_blacklight) — Privacy Online and Digital Divide on Online Privacy
- [themains/gov_speed](https://github.com/themains/gov_speed) — Speed Test Government Websites
- [themains/pwned_voters](https://github.com/themains/pwned_voters) — Have I Been Pwned? Yes. Evidence from HIBP and Emails From Voter Registration Files.
- [themains/gov_security](https://github.com/themains/gov_security) — We run gov domains using spiderfoot to estimate the security of the government websites.
- [themains/pwned_survey](https://github.com/themains/pwned_survey) — How Often Are Americans' Accounts Breached?
