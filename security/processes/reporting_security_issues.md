# How to report a Security Issue

```admonish warning
DO NOT submit GHSA patches to the public repository!

All GHSA related mitigations must be submitted to the private fork associated with the GHSA for review and embargo. If
a private fork does not exist, please request one to be created. Mitigations will be made public as part of the GHSA
disclosure process.

For more information on the EDK II / EDK2 Platforms GHSA process see the [Infosec GHSA Process](current_infosec_ghsa_process.md)
```

```admonish important
Due to the high number of GHSA submissions, the triage and mitigation timelines may be extended. Please work with the maintainers to ensure that all patches are applied to the private GHSA fork and reviewed as soon as possible.
```

## How Security Issues are Evaluated

When a Tianocore Security Issue is entered, the issue is evaluated by the **Infosec** group to determine if the issue is
a security issue or not. If it is not deemed to be a security issue, then the issue is converted to a standard issue and
follows the normal issue resolution process. If the issue is confirmed to be a security issue, then the priority,
severity, and impact of the issue is assessed by the **Infosec** group. Discussions, resolution, and patches are
completed within GHSA. A date for public disclose is determined, and on that date the issue is made public and added to
the list of Security Advisories.

If you believe you have found a security vulnerability (per [MITRE’s definition](https://cwe.mitre.org/documents/glossary/index.html#Vulnerability)),
please submit the report as an [EDK II security advisory](https://github.com/tianocore/edk2/security/advisories/new).
Please include the requested information (as much as you can provide) to help us better understand the nature and scope
of the possible issue.

For issues found in [edk2-platforms](https://github.com/tianocore/edk2-platforms), please submit reports as an
[edk2-platforms security advisory](https://github.com/tianocore/edk2-platforms/security/advisories/new) instead.

The following will help us triage and advance the report more quickly:

- Proof-of-concept or exploit code
- Proposed patch

Priority will be given to reports that include proof-of-concept or exploit code. EDK II Infosec may decide to reduce the
Severity of the report to Low if a proof-of-concept or exploit code is not included in the report. Alternatively, EDK II
Infosec may decide not to accept issues without this exploitability insight.

Please analyze AI-generated results before submitting a report. Use the capabilities of AI models to generate
proof-of-concept code and suggested patches, then include them in the report.

The outputs of tools are not sufficient. Although automation tools and fuzzers and scanners are common trade practice
in the security community, they often produce many results for further investigation and can yield many false positives.
Reports from automated tools or scans must include additional analysis to demonstrate the exploitability of the
vulnerability.

If you are interested in being involved in the evaluation of Tianocore Security Issues, then please send an email
request to join the Tianocore Infosec group to the Tianocore Community Manager or one of the Tianocore Stewards.

```admonish warning
Never send any details related to a security issue in email.
```

Also, Tianocore Infosec team members should only share details of unmitigated issues within the draft GHSA. Any sharing
of unmitigated issues on un-encrypted email or open source prior to embargo expiry may lead to removal from the Infosec
group.

Now that Tianocore is a [CNA](https://cve.mitre.org/cve/cna.html), namely
[cvedetails.com - Tianocore-Edk2](https://www.cvedetails.com/product/64326/Tianocore-Edk2.html?vendor_id=19679),
CVE issuance will be a “Must” for Tianocore content and “May” for downstream derivatives of Tianocore (open or closed).

We request that the reporter perform the initial CVSS calculation. It is recommended to use
[CVSS:3.1/AV:L/AC:L/PR:L/UI:N/S:U/C:L/I:H/A:L](https://www.first.org/cvss/calculator/3.1#CVSS:3.1/AV:L/AC:L/PR:L/UI:N/S:U/C:L/I:H/A:L).
If reporter doesn’t wish to grade, then Infosec will propose a grade and share w/ reporter prior to applying the
grading.

The Tianocore Infosec team uses the following flow to evaluate items
![Tianocore Security Issue Evaluation Flowchart](https://github.com/jwang36/tianocore.github.io/raw/master/security/flowchart.svg?sanitize=true)

## Security Bugs Discovered Using AI

If an AI tool directly identifies a security vulnerability in TianoCore code, the vulnerability is treated as public
information once reported and confirmed by a member of TianoCore Infosec in the GHSA item. Any public work related to
the finding **must not** begin until Infosec has explicitly confirmed the report as an AI-discovered issue in the GHSA
item. This includes the AI tool using standard, public analysis tools and fuzzers to find the issue. Industry experience
has shown that vulnerabilities discovered through AI-discovered analysis often surface independently across multiple
parties within a short period of time, so delaying public acknowledgment mainly increases the period during which others
may be aware of the issue while no fix is available. Reports selected to fall in this category are not eligible for the
standard 60-day embargo described in the GHSA process.

The GHSA remains private until the fix is merged into the main (master) branch.

Do not publish detailed reproduction steps or exploit methods for an AI-discovered issue outside of GHSA. It is
acceptable to note that a reproduction method exists though. Be prepared to provide it privately, through GHSA, upon
request.

If the AI tool did not directly identify the vulnerability, and was only used to generate reproduction code, test cases,
or other supporting artifacts for an issue found through other means, the report follows the standard disclosure process
described above, including the existing embargo option.

To help the Infosec group review AI-discovered reports quickly, please also ensure the following information is included:

- Whether the issue was discovered by an AI tool.
- The affected version or commit hash, confirmed against the current code.
- Whether you reproduced the issue and how, or a clear note that you could not.
- The specific package, file, function, and lines involved, and the actual impact rather than a speculative one.
- A short, simple summary at the top, before any supporting detail.
- The AI tool or model and version used to identify the finding.

AI tends to generate very verbose reports. Reducing the bloat and focusing on the key information listed above helps the
Infosec group quickly understand and act on the report.

Reports missing this information will take longer to review and may be sent back for more detail before the Infosec
group can act on them.

This is in addition to, and does not replace, the existing guidance above to analyze AI-generated results, include
proof-of-concept or exploit code where possible, and provide a CVSS score.

## Security Advisories

List of current EDK II Security Advisories can be found at:

- **[Published GHSAs](https://github.com/tianocore/edk2/security/advisories?state=published)**
- **[Security Advisory Log Gitbook](https://tianocore-docs.github.io/SecurityAdvisory/draft/)** (no longer maintained)

List of all Third Party EDK II Security Advisories can be found at:

- **[Third Party Security Advisory Log](https://www.tianocore.org/tianocore-wiki.github.io/security/advisories/third_party_security_advisories.html)**
