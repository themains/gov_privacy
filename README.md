## Privacy on Government Websites

How often does The Markup's Blacklight detect third-party cookies, ad trackers
and keylogging on government pages? We summarize scans from January and
February 2025 for four lists of addresses.


### What the Blacklight scans cover

Each percentage uses one observation per successful scan linked to a listing.
Common Crawl can include several pages on the same host. A page with no usable
scan contributes to neither the numerator nor the denominator.

| Source | Distinct listing keys | Archived files | Successful scans linked | At least one ad tracker |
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
the distinction between slashes and underscores. Like the spider, we
lowercase addresses and remove trailing slashes. We also ignore HTTP versus
HTTPS so that either scheme can match a bare domain in the US list.
The spider can retry its availability check over HTTP, but still sends the
original address to Blacklight.

A matching key can represent several listings. For example, 15 successful
Common Crawl scans each match more than one spelling of an address.
Some servers treat the scheme, case or trailing slash as significant, so
the scan may describe a different page from the one listed. Repeated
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
* [Combine And Analyze](scripts/combine_analyze.ipynb)

## 🔗 Adjacent Repositories

- [themains/private_blacklight](https://github.com/themains/private_blacklight) — Privacy Online and Digital Divide on Online Privacy
- [themains/gov_speed](https://github.com/themains/gov_speed) — Speed Test Government Websites
- [themains/pwned_voters](https://github.com/themains/pwned_voters) — Have I Been Pwned? Yes. Evidence from HIBP and Emails From Voter Registration Files.
- [themains/gov_security](https://github.com/themains/gov_security) — We run gov domains using spiderfoot to estimate the security of the government websites.
- [themains/pwned_survey](https://github.com/themains/pwned_survey) — How Often Are Americans' Accounts Breached?
