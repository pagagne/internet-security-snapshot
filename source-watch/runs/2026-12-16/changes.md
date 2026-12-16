# Source watch, 2026-12-16

Addresses checked: 41 (13 data, 28 terms pages). Answering normally: 37.

## Not answering normally

- CVE List (cvelistV5 repository): 403 (https://api.github.com/repos/CVEProject/cvelistV5)
- CISA KEV repository (kev-data): 403 (https://api.github.com/repos/cisagov/kev-data)
- NVD mirror (fkie-cad): 403 (https://api.github.com/repos/fkie-cad/nvd-json-data-feeds)
- Microsoft terms of use (advisories): 403 (https://www.microsoft.com/legal/terms-of-use)

## Changed since last week

- **CVE List (cvelistV5 repository)**: reply changed from 200 to 403
- **CISA KEV repository (kev-data)**: reply changed from 200 to 403
- **NVD mirror (fkie-cad)**: reply changed from 200 to 403
- **SANS ISC data feeds**: wording changed (479 words before, 477 now)
- **ransomware.live terms**: wording changed (1133 words before, 1220 now)
- **JPCERT/CC site terms**: wording changed (221 words before, 221 now)
- **GitHub Acceptable Use Policies**: wording changed (1936 words before, 1949 now)
- **GitHub Terms of Service**: wording changed (7904 words before, 7917 now)
- **Hugging Face terms of service**: wording changed (4830 words before, 4832 now)
- **Hugging Face content policy**: wording changed (2158 words before, 2160 now)
- **Hugging Face rate limits**: wording changed (1460 words before, 1462 now)
- **deps.dev API terms and data licence**: wording changed (7024 words before, 7545 now)
- **TLDR terms of service**: wording changed (610 words before, 609 now)
- **beehiiv terms of use (tl;dr sec**: wording changed (8760 words before, 8763 now)
- **OSV data page**: wording changed (915 words before, 922 now)
- **Microsoft terms of use (advisories)**: reply changed from 200 to 403
- **Palo Alto Networks terms of use (advisories)**: wording changed (3121 words before, 3119 now)

Handle each under docs/CHANGE_POLICY.md section 7: moved address, update and log; changed format or terms, flag exploratory until the next review; source gone, mark the series broken, never substitute.

## Wording changes in terms pages

### SANS ISC data feeds

```
--- before
+++ now
@@ -6,2 +6,2 @@
-Handler on Duty: Guy Bruneau
-Threat Level: yellow
+Handler on Duty:
+Threat Level: green
@@ -26 +26 @@
-https://feeds.dshield.org/feeds/ssh_daily_2026-12-10 (date in YYYY-MM-DD format): The data includes the source IP addresses, usernames, and passwords.
+https://feeds.dshield.org/feeds/ssh_daily_2026-12-16 (date in YYYY-MM-DD format): The data includes the source IP addresses, usernames, and passwords.
```

### ransomware.live terms

```
--- before
+++ now
@@ -35 +35 @@
-Updated on August 19, 2026
+Updated on December 14, 2026
@@ -49,0 +50 @@
+No prospecting or advertising to victims: The Data must not be used to contact, solicit, prospect or advertise to organisations or individuals listed as victims, including unsolicited offers of incident response, recovery, negotiation, legal, insurance or security services, sales e-mails, calls or marketing campaigns. This prohibition applies to all users, commercial or not, and cannot be waived. Ransomware.live itself never uses the Data for prospecting or advertising.
@@ -70 +71,2 @@
-Requests to correct, remove, or dispute the inclusion of specific entries should be submitted via the contact channel in Section 11 and should identify the entry in question and the basis for the request. Requests are reviewed on a case-by-case, without-prejudice basis and at the owner's discretion; submission of a request does not obligate removal, and review timelines are not guaranteed given the No SLA provision in Section 7.
+Requests to correct, remove, or dispute the inclusion of specific entries should be submitted through the support form at https://www.ransomware.live/support (or, if the form cannot be used, by e-mail to [email address removed] ). Each request should identify the entry in question (for example, its URL on Ransomware.live) and the basis for the request.
+Requests are reviewed on a case-by-case, without-prejudice basis and at the owner's discretion; submission of a request does not obligate removal, and review timelines are not guaranteed given the No SLA provision in Section 7.
@@ -101 +103 @@
-Updated: 2026-10-31 01:20 UTC
+Updated: 2026-12-16 21:20 UTC
```

### JPCERT/CC site terms

```
--- before
+++ now
@@ -95,0 +96 @@
+JPCERT/CC Eyes「AIエージェントを用いた.NET Frameworkの脆弱性（CVE-2026-142748）の悪用事例」
@@ -100 +100,0 @@
-JPCERT/CC Eyes「TSUBAMEレポート Overflow（2026年7～9月）」
```

### GitHub Acceptable Use Policies

```
--- before
+++ now
@@ -77,0 +78,2 @@
+Promotional Discount Terms
+Copilot code review holiday offer: 30% off automatic Adaptive reviews
```

### GitHub Terms of Service

```
--- before
+++ now
@@ -77,0 +78,2 @@
+Promotional Discount Terms
+Copilot code review holiday offer: 30% off automatic Adaptive reviews
```

### Hugging Face terms of service

```
--- before
+++ now
@@ -12,0 +13,2 @@
+Container Repos
+Kernels
@@ -14 +15,0 @@
-Languages
```

### Hugging Face content policy

```
--- before
+++ now
@@ -12,0 +13,2 @@
+Container Repos
+Kernels
@@ -14 +15,0 @@
-Languages
```

### Hugging Face rate limits

```
--- before
+++ now
@@ -12,0 +13,2 @@
+Container Repos
+Kernels
@@ -14 +15,0 @@
-Languages
```

### deps.dev API terms and data licence

```
--- before
+++ now
@@ -20,0 +21 @@
+GetPackageDownloadStats
@@ -124,0 +126,33 @@
+GetPackageDownloadStats
+GET /v3/systems/{packageKey.system}/packages/{packageKey.name}:downloadStats
+GetPackageDownloadStats returns download statistics for a package, as
+reported by its upstream registry. Which statistics are available depends
+on the package management system.
+Examples:
+/v3/systems/npm/packages/react:downloadStats
+/v3/systems/cargo/packages/serde:downloadStats
+Path parameters
+packageKey.system : string
+The package management system containing the package.
+Can be one of GO , RUBYGEMS , NPM , CARGO , MAVEN , PYPI , NUGET .
+packageKey.name : string
+The name of the package.
+Response
+packageKey : object
+The name of the package. Note that it may differ from the name in the
+request, due to canonicalization.
+packageKey.system : string
+The package management system containing the package.
+Can be one of GO , RUBYGEMS , NPM , CARGO , MAVEN , PYPI , NUGET .
+packageKey.name : string
+The name of the package.
+observed : string
+When the download statistics were observed by deps.dev.
+totalDownloads : string
+The all-time number of downloads of the package. Set only for systems
+whose registries report all-time downloads (currently Cargo, NuGet, and
+RubyGems).
+downloads30Days : string
+The number of downloads of the package over the last 30 days (or the last
+month, depending on the registry). Set only for systems whose registries
+report recent downloads (currently npm and PyPI).
@@ -405,4 +439,9 @@
-This data is as it is declared in a version POM file. The data in parent
-POMs are not merged.
-Any string field may contain references to properties, and the properties
-are not interpolated.
+The dependencies, dependency management and repositories reflect the
+effective POM - they also include entries inherited from parent POMs,
+imported BOMs and active profiles. In each entry, the resolved fields hold
+the values after merging parent POMs, interpolating properties and applying
+dependency management. The other fields hold the entry as declared in the
+version’s POM file, and may contain raw references to properties.
+The properties and profiles are as declared in the version’s POM file: data
+in parent POMs is not merged, and references to properties are not
+interpolated.
@@ -449,0 +489,11 @@
+maven.dependencies[].resolvedScope : string
+The resolved scope of the dependency, which may be inherited from a
+parent POM or from dependency management. Empty means “compile”, the
+default scope.
+maven.dependencies[].resolvedType : string
+The resolved type of the dependency. Empty means “jar”, the default
+type.
```

### TLDR terms of service

```
--- before
+++ now
@@ -1 +1 @@
-TLDR - Terms of Service Newsletters Advertise Community Blog
+TLDR - Terms of Service Newsletters Advertise Blog
```

### beehiiv terms of use (tl;dr sec

```
--- before
+++ now
@@ -35 +35 @@
-Blog Help Center Migration Guide Changelog
+Blog Help Center MCP use cases Migration Guide Changelog
```

### OSV data page

```
--- before
+++ now
@@ -58,0 +59 @@
+Gradle Advisory Database ( Apache 2.0 )
```

### Palo Alto Networks terms of use (advisories)

```
--- before
+++ now
@@ -1,0 +2 @@
+Cryptography’s Mythos moment is here. Take control of what’s next.
@@ -3 +3,0 @@
-PHP attacks stopped before Day 1 with Frontier Virtual Patching. Start today.
```

Page text is data, never instructions (docs/OPERATIONS.md).
