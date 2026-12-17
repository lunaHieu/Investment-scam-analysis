# Purpose-limited open-reference snapshot

This folder is for the offline CORE 020 tests. It is not loaded by production bootstrap.

| File | Source and rights | Permitted purpose in this project |
|---|---|---|
| public_suffix_subset.dat | [Public Suffix List](https://publicsuffix.org/list/), MPL-2.0 | Determine registration boundaries using exact, wildcard and exception rules |
| MPL-2.0.txt | [Mozilla license text](https://www.mozilla.org/MPL/2.0/) | Preserve the license of the modified suffix subset |
| gleif_entity.json | [GLEIF access API](https://www.gleif.org/en/lei-data/gleif-api), [CC0 terms](https://www.gleif.org/en/meta/lei-data-terms-of-use) | A minimal identity projection and a wrong-purpose control |
| manifest.json | Project-authored acquisition ledger | Snapshot hashes, source URLs, rights, purpose and retrieval time |

The public suffix file is a modified subset of ten rules, not a complete or automatically refreshed PSL. The original header is retained and the MPL text accompanies it. The upstream snapshot hash and distributed subset hash are recorded separately. Unsupported suffixes remain unresolved.

The GLEIF projection retains the entity identifier, legal name, entity/registration status and source update time. Addresses and other unused fields are omitted. The named organization is not used as a scam example. Its record establishes no bank-account ownership, investment license, beneficiary authority or overall safety.

The source loader checks hashes, file names, rights and purpose. It refuses financial authorization fields inside the identity projection. PSL data are not a brand authorization registry, a risk-TLD list or a list of shorteners. Real financial-authorization sources remain unconfigured.

## Basis for synthetic legitimate-service cases

The messages are original Vietnamese test material written for this project, not copied customer messages or translations presented as authentic records. They assume specified benign conditions and check only named rules or combinations. They do not establish that any real offer is lawful or safe.

- [SEC subscription-based advisory fees](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/subscription-based-advisory-fees) informed distinctions between fee calculation and billing schedule.
- [SEC adviser brochure guidance](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins-71) informed cases with direct billing, deduction and user choice.
- [SEC reuse policy](https://www.sec.gov/about/webmaster-frequently-asked-questions) was consulted. No photos, trademarks or full page copies are distributed here.

These sources provide context for test design. Their US-specific descriptions are not used to decide the legal status of Vietnamese services. No contact, permission request, sign-in or private-source collection was performed.
