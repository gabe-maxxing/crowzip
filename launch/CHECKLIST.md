# Publication checklist

## Before the release

- [ ] Merge the launch PR, confirm CI is green, check the MIT code license and confirm redistribution terms for the benchmark text. The paper metadata lists CC BY 4.0 for the report. Replace `{WECHAT_ID}` before posting.
- [ ] Check that the paper, repository, MCP and support links open when signed out. The requested `https://corvus.gent/research` homepage returned HTTP 404 on 29 November 2026. Use the direct PDF link in outreach until the homepage resolves.

## Zenodo

1. Open [Zenodo](https://zenodo.org/) → **Log in** → **Log in with GitHub** → **Authorize zenodo**. If already signed in through another method, open your account settings → **Linked accounts**, connect GitHub and authorize.
2. Open your profile menu → **GitHub** or visit [Zenodo’s GitHub integration](https://zenodo.org/account/settings/github/). Click **Sync now** if the list is stale, then switch **gabe-maxxing/crowzip** to **On**. Confirm the repository is public and the GitHub webhook is active. [Enable a repository](https://help.zenodo.org/docs/github/enable-repository/)
3. On GitHub open **crowzip → Releases → Draft a new release**. Under **Choose a tag**, type `v1.0.0` → **Create new tag**. Set **Target** to the merged launch commit, paste the title `crowzip v1.0.0` and paste the body of [the draft notes](RELEASE-v1.0.0.md). Save as a draft until ready. At launch click **Publish release**. [GitHub release controls](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository)
4. Return to Zenodo’s **GitHub** page → **crowzip**, open the archived `v1.0.0` release and copy its version DOI. Confirm title, author, ORCID, MIT license and the correct archive contents. If ingestion fails, inspect the webhook and Zenodo integration status before retrying. [Archive a GitHub release](https://help.zenodo.org/docs/github/archive-software/github-upload/)
5. Replace the README badge with the Zenodo record’s **DOI → Markdown** snippet. Add `doi: "<VERSION_DOI>"` at the root of `CITATION.cff` and link the version DOI from the GitHub release. Update the first comment with the same DOI when available. A separate preprint deposit can get its own DOI if you choose to archive the paper independently.

## ORCID

1. Sign in at [ORCID](https://orcid.org/signin) → **My ORCID record**. Confirm the iD matches `0009-0001-1086-5062`.
2. Click the pencil by **Biography** → paste the text below → set visibility → **Save changes**.

> I’m Gabriel Van Langenhove, founder of Corvus and an independent researcher. I study how language-model agents communicate across tokenizers, coordinate through shared memory, and preserve intent under tight context budgets. Crow code is my first experiment in this direction.

3. Click the pencil by **Keywords** → **Add keyword** → add each on a separate row → **Save changes**. Paste: `multi-agent systems`, `LLM agents`, `agent communication`, `prompt compression`, `tokenization`, `efficient inference`.
4. Click the pencil by **Websites & social links** → **Add a link** → paste name and URL → **Save changes**. Use `Corvus | https://corvus.gent`, `crowzip | https://github.com/gabe-maxxing/crowzip`, `LinkedIn | https://www.linkedin.com/in/gabe-maxxing`.
5. **Employment → + Add → Add employment**. Organization `Corvus`, role/title `Founder`, city `Ghent`, country `Belgium`. Use the actual start date if you want it shown, leave end date blank for the current role, set visibility, then click **Save changes**. [ORCID profile fields](https://info.orcid.org/ufaqs/what-information-does-a-biography-item-contain/)
6. **Works → + Add → Add DOI** (displayed as **Add work with a DOI** in ORCID help) → paste the Zenodo version DOI → retrieve metadata → verify the author/title/type → **Save changes**. Add the paper separately when its DOI is available. [ORCID Works help](https://support.orcid.org/hc/en-us/articles/360006973133-Add-works-to-your-ORCID-record)

## Google Scholar

1. Sign in → open [Scholar](https://scholar.google.com/) → **My profile** → fill in **Name** `Gabriel Van Langenhove`, **Affiliation** `Founder, Corvus | Independent researcher`, **Areas of interest** `Multi-agent systems, prompt compression, LLM agents, tokenization, agent communication`, **Homepage** `https://corvus.gent` → **Next**. For email verification, use an institutional address you can legitimately verify if available.
2. Select only publications you authored → **Next** → choose email review for proposed updates → **Make my profile public** → **Done**. Confirm the shared profile link in a signed-out window. Scholar requires a verified institutional email for inclusion in profile search.
3. For the paper, click **+ → Add articles**, search the title below, then select the correct record. If it has yet to appear, **+ → Add article manually** → enter the title, author `Gabriel Van Langenhove` and year `2026`, then save. Merge duplicate records if Scholar later indexes the paper. [Scholar profiles help](https://scholar.google.com/intl/en/scholar/citations.html)

> Zip once, unzip personally: a shared brain of heterogeneous LLM agents on zero hardware

## arXiv

1. [Register or sign in](https://arxiv.org/user/) → verify your email → **Start New Submission** → accept the submission agreement → select **Computer Science → Multiagent Systems (cs.MA)**. Prepare the LaTeX source, bibliography and figures from the [paper source](https://github.com/gabe-maxxing/gabe-maxxing/tree/main/paper/thesis). Include the corresponding metadata and abstract from [the publication folder](https://github.com/gabe-maxxing/gabe-maxxing/tree/main/paper/publish).
2. If arXiv prompts for endorsement, choose **Request endorsement** and keep the email with your personal endorsement code. Find a recent relevant cs.MA paper from a researcher you know. On its abstract page click **Which authors of this paper are endorsers?** and confirm the person and domain shown. Ask Bo Kang or Tijl De Bie for feedback or an introduction if neither qualifies. [arXiv endorsement help](https://info.arxiv.org/help/endorsement.html)
3. Once endorsed, return to the submission → upload the source archive → review the compiled PDF → paste title, author and abstract → add **Computation and Language (cs.CL)** under **Cross lists** if offered. Follow any separate eligibility prompt the submission UI displays. Confirm category relevance, preview and submit when ready.

**Endorsement email**

> Subject: arXiv cs.MA endorsement request — Crow code<br>
> Hi [Name], I’m an independent researcher in Ghent studying compact, readable coordination messages for LLM agents with different tokenizers. I’m preparing my first cs.MA submission, “Zip once, unzip personally,” with a planned cs.CL cross-list. Your work on [specific paper] connects to [specific experiment]. If you have time to read the draft and think it fits cs.MA, would you consider endorsing my submission? I’ve included the arXiv request and the draft below. Thank you, Gabriel<br>
> [Paper PDF] · https://orcid.org/0009-0001-1086-5062<br>
> [Forwarded personal arXiv endorsement request]
