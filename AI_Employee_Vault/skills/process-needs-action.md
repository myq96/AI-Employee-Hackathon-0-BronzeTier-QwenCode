---
name: process-needs-action
description: |
  Process files in the Needs_Action folder of the AI Employee vault.
  Reads pending items, creates plans, executes actions, and manages approvals.
  Use when there are files waiting in /Needs_Action that require processing.
---

# Process Needs Action Skill

This skill processes all pending items in the `/Needs_Action/` folder of the AI Employee vault.

## Usage

```bash
claude --cwd /path/to/AI_Employee_Vault "Process all files in Needs_Action folder"
```

Or trigger via orchestrator:

```bash
python scripts/orchestrator.py /path/to/AI_Employee_Vault
```

## Process Flow

### 1. Read Input Files

For each file in `/Needs_Action/`:
- Read the file content and metadata
- Identify the type (email, file_drop, whatsapp, etc.)
- Extract priority and status from frontmatter

### 2. Create Plan

For each item, create a plan file in `/Plans/`:

```markdown
---
created: 2026-03-14T10:30:00Z
status: in_progress
source: FILENAME.md
---

# Plan: [Brief description]

## Objective
[Clear statement of what needs to be accomplished]

## Steps
- [ ] Step 1
- [ ] Step 2
- [ ] Step 3

## Approval Required
[Yes/No - if yes, create approval request]

## Notes
[Any relevant notes or considerations]
```

### 3. Execute Actions

For each step in the plan:
- Execute if no approval required
- Create approval request if needed
- Update plan status

### 4. Create Approval Requests (if needed)

For actions requiring human approval, create file in `/Pending_Approval/`:

```markdown
---
type: approval_request
action: [action_type]
created: 2026-03-14T10:30:00Z
status: pending
---

# Approval Required

## Action Details
[Describe what action is needed]

## To Approve
Move this file to /Approved folder

## To Reject
Move this file to /Rejected folder
```

### 5. Update Dashboard

After processing:
- Count remaining items in Needs_Action
- Count pending approvals
- Update Dashboard.md with current status

### 6. Move Completed Items

Move processed files to `/Done/`:
- Original input file
- Plan file (if completed)
- Any generated outputs

## Example Session

```
Processing FILE_document.pdf.md...
  - Identified as: file_drop
  - Created plan: PLAN_review_document.md
  - No approval required
  - Executing: Review document content
  - Moving to Done: ✓

Processing EMAIL_client_inquiry.md...
  - Identified as: email
  - Created plan: PLAN_reply_to_client.md
  - Approval required: Yes (new contact)
  - Created approval request: PENDING_APPROVAL_email_reply.md
  - Waiting for human approval

Dashboard updated: 1 pending, 1 awaiting approval
```

## Rules Reference

Always follow the rules in `Company_Handbook.md`:

| Scenario | Auto-Execute | Require Approval |
|----------|--------------|------------------|
| Reply to known contact | ✅ | - |
| Reply to new contact | - | ✅ |
| Payment < $100 existing | ✅ | - |
| Payment any new payee | - | ✅ |
| Delete files | - | ✅ |

## Error Handling

If processing fails:
1. Log the error to `/Logs/`
2. Create error file in `/Needs_Action/ERROR_[timestamp].md`
3. Update Dashboard with alert
4. Continue processing other items

## Output Format

All outputs should be:
- Markdown files in appropriate folders
- Clear frontmatter metadata
- Actionable checkboxes
- Timestamped entries

---

*Skill version: 0.1 (Bronze Tier)*
