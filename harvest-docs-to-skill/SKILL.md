---
name: harvest-docs-to-skill
description: >-
  Use when the user names a library, CLI, API, or guidelines repo (or gives docs
  URLs) and asks to harvest its documentation into a new reusable skill, or to
  refresh an existing skill against newer docs.
---
## When to Use
Use this when the user names a library, CLI, framework, or API, or hands over documentation URLs, and asks you to "harvest" the docs into a new reusable skill. The same steps apply when they want an existing skill refreshed against newer docs.

## Procedure
1. **Scope the harvest.** Pin the target version, the docs entry points (stable docs, API reference, examples gallery, changelog), and any topics the user cares about. If no version is given, default to the current stable release and say so in the skill.

2. **Delegate extraction to an executor subagent.** Doc crawling is multi-step work, so don't do it inline. If you are already running as an executor, crawl it yourself instead of starting another one. In the brief, include the URLs, the version, and the topics. Ask the executor for a dense markdown digest written to `<name>/digest.md` in a harvest working directory (specified by the user or inferred from the environment), covering:
   - the API surface (key classes, functions, signatures, CLI flags),
   - canonical usage (copy-ready code snippets),
   - idioms and patterns,
   - pitfalls and version gotchas,
   - the docs' own source URLs for each section.

   For GitHub repos, start with `git clone --depth 1` and read the files locally. Fetching the HTML repo page returns almost nothing, and the unauthenticated GitHub API is rate-limited. Record the commit SHA you harvested. For everything else, the executor should fetch pages with WebFetch, use WebSearch to find missing sub-pages, and fall back to `curl` in Shell for raw sources (for example `raw.githubusercontent.com`, or `.md`/`.rst` files in the project repo). It should report every section it couldn't reach.

3. **Use the browser only when fetching fails.** If the pages are JavaScript-rendered, sit behind a login, or come back empty from WebFetch and curl, send a narrow computerUse subagent to the exact page with instructions to copy the content out or save the page to a file in a working directory (specified by the user or inferred from the environment). Only one computerUse run happens at a time.

   **Reuse agent-ready sources.** If the source already ships an `AGENTS.md`, `SKILL.md`, a review command or prompt file, or an official companion skill, use it as the base and merge in the fuller docs rather than starting from scratch. Note any official companion skill in the result. If sources disagree, keep the fuller wording, record the conflict in Pitfalls, and follow the stricter rule (for accessibility, the more conservative one).

4. **Verify against the real tool.** Have the executor install the library in your environment (`pip install`, `npm install`, `uv`, or the CLI installer) and run the key snippets from the digest. Fix or flag anything that fails, and check that `import` names, signatures, and flags match the installed version. For docs-only sources with nothing to install, such as guidelines or style guides, verify by count instead: compare rules or items per section between the source and the body, and check that sections meant to be verbatim are verbatim.

5. **Distill the doctrine.** Read the digest and name the tool's underlying philosophy and structural constraints in a few short rules (for example "stay symbolic; truncate last" or "build before animate"). The doctrine goes at the end of the description and leads the body.

6. **Draft the skill.** Write it to `<name>/SKILL-body.md` in that same harvest working directory (specified or inferred), with these parts:
   - **Name**: kebab-case, usually the tool's name.
   - **Description**: one line that starts with when to use it, then the coverage, then `Doctrine:` and the rules. This line is all a reader sees when deciding whether to load the skill, so lead with the trigger.
   - **When to Use**: clear triggers.
   - **Procedure / core reference**: step-by-step usage built around real tools and commands.
   - **Pitfalls**: non-obvious traps.
   - **Verification**: a checklist for confirming the work was done right.

   Keep it generic. Leave out assistant-specific details (which repo, which person, which channel), because skills are shared across every assistant.

   Strip vendor house style. When the source is one company's docs or guidelines and the skill is meant to be general-purpose, remove that vendor's branding, product plugs, house copywriting rules, logo and font guidance (for example a named in-house typeface), and anything else that applies only to the vendor's own products. Keep them only when the user asks for a vendor-specific skill.

7. **Save and check it.** Subagents can't save skills, so the main assistant saves it with UpdateSkill (action `write`, passing the body as `$file:` plus the path). Each saved body is cut off silently at about 100 KB. For anything bigger, split it into linked skills, such as `<name>` for the core reference and `<name>-examples` for the gallery, and add a line at the end of the core skill pointing to the other. After saving, compare the tail of the saved `<id>/SKILL.md` in the skills directory (specified by the user or inferred from the environment) against the source to confirm nothing was cut. Tell the user about the new skill as a `sand-workflow:<id>` link.

## Pitfalls
- **Truncation.** Bodies over about 100 KB are cut off without an error, so always check the tail after saving.
- **Incomplete crawls.** Docs sites hide sub-pages behind sidebars and "next" links. Check the digest against the site's table of contents and sitemap.
- **Version drift.** Blog posts and old answers describe deprecated APIs. Prefer the official docs for the pinned version, and the changelog for breaking changes.
- **Blocked fetches.** Some hosts reject WebFetch. Fall back to `curl`, then to the docs repo's raw files, then to the browser.
- **Vendor leakage.** General skills harvested from one company's guidelines often keep its brand, fonts, and copy rules. Strip them unless the user wants the vendor-specific version.
- **Licensing.** Copy code examples only when the docs' license allows it (for example MIT), and note the license and source URL in the skill.

## Verification
- For code tools, `import` names, signatures, and CLI flags match the installed version, and the key snippets ran in your environment without errors.
- For docs-only sources, the rule counts per section match the source, and verbatim sections are identical.
- The SKILL.md has frontmatter with `name` and `description`, and the description leads with when to use it.
- Every saved skill's tail matches its source, so nothing was truncated.
- The source URLs and version are recorded in the skill.
- A general-purpose skill carries no vendor branding, product plugs, or house-style rules.
