# Sources: "Half a second"

Story: the XZ Utils backdoor, CVE-2024-3094. Checked 30 December 2026.

| Line | Source |
|---|---|
| March 2024, one engineer | Andres Freund's report, 29 March 2024: https://www.openwall.com/lists/oss-security/2024/03/29/4 and https://en.wikipedia.org/wiki/XZ_Utils_backdoor |
| A login half a second too long (0.299 s to 0.807 s) | the timings in the same report, copied at https://seclists.org/oss-sec/2024/q1/268 |
| Hidden back door in XZ, a tool Linux servers rely on | the report; https://lwn.net/Articles/967194 |
| Score 10 out of 10 | https://en.wikipedia.org/wiki/XZ_Utils_backdoor and https://snyk.io/blog/the-xz-backdoor-cve-2024-3094/ |
| The name on the code: Jia Tan, became a maintainer | https://en.wikipedia.org/wiki/XZ_Utils_backdoor ; https://securelist.com/xz-backdoor-story-part-2-social-engineering/112476/ |
| More than two years: first patch 29 October 2021, bad release February 2024 | search summaries of the timelines at https://tuxcare.com/blog/xz-compromise/ and https://securelist.com/xz-backdoor-story-part-2-social-engineering/112476/ |
| Caught before it reached most servers | the report: "not yet widely been integrated by linux distributions" |
| Nobody has proved who it was | no source found that names a person; https://duo.com/decipher/3-things-we-still-don-t-know-about-the-xz-backdoor |

Careful points: some reports date the first patch to April 2022, which would be under two years. "Jia Tan" is an account name and may be more than one person, so the video says "the name on the code" and shows a figure without a face. Pages were read through search results, not opened in full.
