---
name: aol-research-outreach
description: Draft, and only with explicit approval send, personalized outreach emails to researchers found through Academic Online (AOL). Covers collaboration invitations, grant team and co-PI invitations, invitations to review, advise or speak, and introduction requests. Use this whenever the user asks to email, contact, reach out to, invite or write to researchers or "the candidates", including right after another workflow produced the list. It grounds every message in verified AOL facts such as real papers, grants and roles. It never guesses email addresses, prefers mailbox drafts to direct sending, and requires the user to approve the exact recipients and text before anything goes out.
compatibility: Requires the Academic Online (AOL) MCP server and the aol_mcp scope, plus aol_researchers_read; a mail connector is optional (drafts only until approved).
metadata:
  publisher: Academic Online
  version: "1.1.0"
  scopes: "aol_mcp aol_researchers_read"
---

# Research outreach

A good academic cold email is short, specific, and easy to say yes or no to. A bad one is generic,
flattering, or wrong about the recipient's work. It goes out under the user's name, and a sent
email cannot be recalled. This skill makes messages accurate and personal, and keeps the user in
control of what is sent.

## Non-negotiables

1. **The user approves before anything is sent.** Approval means the user has seen the final
   recipients, addresses and text in this conversation, and said to send them.
   - "Email Dr. X" or "send them once I've approved" is a request to prepare, not approval.
   - If the user explicitly waives review ("no need to show me, just send"), you may send. List
     exactly what was sent afterwards.
   - Creating drafts in the user's mailbox is fine before approval, because drafts don't leave the
     mailbox.
2. **Use only addresses from a reliable source**: the AOL `email` field, the user, or an official
   page you actually opened. Never construct one from a name pattern (first.last@...). If the
   address is missing, mark it missing and say where it could be found.
3. **Make only true claims about the recipient.** Every paper, grant, role and shared connection
   mentioned must come from AOL data or a source you checked. Never imply prior contact, agreement
   or interest that the user didn't state. A mutual co-author may be named only if AOL shows the
   link.
4. **Leave metrics out of the email.** Mentioning someone's h-index or citation count reads as
   surveillance, and AOL values can be masked or stale. Refer to their work instead.

## Workflow

### 1. Build the brief
Collect these, asking only for what is missing and essential:

- **Sender**: name, title, institution and contact. Use `get_current_user_profile` with `{}` when
  the profile is linked; otherwise ask.
- **Purpose and ask**: what you want, the time commitment, dates and deadline, and what the
  recipient gets out of it.
- **Call to action**: a reply, a 20-minute call, or reading a one-page summary.
- **Tone**: formal academic unless told otherwise.
- **Shared context**: a real mutual colleague or past collaboration. Verify it with
  `get_researcher_collaborators` before mentioning it.

### 2. Resolve each recipient
Map every name to an AOL researcher `id` using `suggest_researcher_names` or
`search_researchers(names=[...])`, and match on institution or field.

If two people share a name and the request doesn't say which one, ask; don't pick. An email to the
wrong person with the same name is a real and embarrassing failure.

### 3. Collect hooks
- `get_researcher_profile`: confirmed name, position, institution, `email` and homepage.
- `get_researcher_publications` with `page_size: 10`: pick **one** recent paper (title and year)
  that connects their work to the ask.
- `get_researcher_grants`: only when the ask is about funding.

One precise, relevant hook beats three generic compliments. If the host has web search, check that
the person still holds the position AOL lists; AOL can lag job moves.

### 4. Draft each email
Use `references/email-patterns.md` for purpose-specific structures. In general:

- **Subject**: specific, for example "Invitation: advisory panel, Federated Learning for Health
  workshop (Mar 12)".
- **Greeting**: "Dear Dr. Last-name," or "Dear Professor Last-name,". Use the AOL position, and no
  first names in cold emails.
- **Opening**: who the sender is, and why this person, through the specific hook.
- **The ask**: what, when, how much time, and what's in it for them.
- **One clear call to action**, plus a line that makes declining easy.
- **Signature**: name, title, institution and contact.
- Length 120-200 words, plain text, no emoji. Don't mention attachments the user hasn't provided.

### 5. Self-check every draft
- Name, title and institution match AOL.
- The hook is accurate (title and year as AOL shows them).
- No unfilled placeholders. Anything unknown is marked **[TO CONFIRM: …]** for the user to fill.
- The drafts genuinely differ from each other: different hook, and different "why you".
- Dates and deadlines are consistent with the brief.

### 6. Present for review
The user approves what they can read, so your reply itself must contain every draft in full:
subject, recipient address and body. This holds even when you also saved the drafts to a mailbox;
a mailbox draft the user hasn't opened is not something they have reviewed. Write the drafts out in
the same reply. Never end on a promise such as "I'm now writing up the text"; the turn ends there,
and the user receives nothing.

Show a summary table, then each full draft:

`Recipient | Institution | Email (source, or MISSING) | Subject | Hook used`

End the reply with the approval question: approve as written, edit, or drop. Make approval easy
("reply 'send all' or name the ones to send"). Wait for the answer.

### 7. Deliver what was approved
- **A mail tool is available** (for example a Gmail or Outlook connector):
  - Before approval, create mailbox drafts if the tool supports them, and still show the full
    text in your reply (Step 6).
  - After approval, send each approved message to its recipient individually, with no shared
    CC/BCC unless asked.
  - Report each tool result.
- **No mail tool**: provide paste-ready text in the reply. If the user wants the drafts kept
  somewhere, save them where they work, using whatever storage connector this host provides:
  - a document (Google Docs, Notion, Word online) with one section per recipient;
  - a sheet with `email,subject,body` columns for mail merge (Google Sheets, Excel online);
  - local `.txt` files or a CSV when the host has a filesystem.

  Create a new document rather than overwriting one, report the link the tool returned, and
  still show every draft in the reply.
- Never say an email was sent unless the tool confirmed it. If the user asked you to send and no
  tool can, say so plainly and hand over the drafts.

### 8. Log and plan follow-up
End with a status table (`Recipient | Status: drafted / sent / blocked (reason) | Date`). Suggest
a follow-up after 7-10 business days, with a two-line follow-up note.

## When the list came from another workflow
After `aol-collaborator-finder`, `aol-grant-team-builder` or `aol-expert-finder`, reuse the IDs and
evidence already gathered; don't search again. Still re-read each profile for the email address
and current position before drafting.
