# KnowledgeOS — Frontend UI Requirements (Updated Version)

## UI Philosophy

Transform the current dashboard-centric interface into a **Knowledge Assistant Workspace** similar to:

* ChatGPT Projects
* Claude Projects
* NotebookLM
* Perplexity

The chat experience becomes the primary workspace, while file management becomes a secondary utility panel.

---

# Overall Layout

Use a **three-panel layout**:

```text
┌────────────────────────────────────────────────────────────────────────────┐
│ Sidebar │                Main Chat Area                │ Right Panel      │
├─────────┼──────────────────────────────────────────────┼──────────────────┤
│         │                                              │ Metrics          │
│ Projects│         Chat Conversation Area              │                  │
│         │                                              │ Upload Files     │
│         │                                              │                  │
│         │                                              │ Process Files    │
│         │                                              │                  │
│         │                                              │ Files Table      │
│         │                                              │                  │
└─────────┴──────────────────────────────────────────────┴──────────────────┘
```

---

# Left Sidebar

Keep existing functionality.

Contains:

* KnowledgeOS Logo
* New Project Button
* Project Search
* Project List

Width:

```text
260px
```

Active project remains highlighted.

---

# Main Area (Primary Workspace)

The center area becomes a ChatGPT-style conversation interface.

---

## Project Header

Display:

```text
Project Name
Project Description
```

Example:

```text
Azure Learning

All Azure learning documents and references.
```

---

## Chat Conversation Area

Display:

```text
User Question

Assistant Response

Sources
```

Example:

```text
User:
What is AKS?

Assistant:
Azure Kubernetes Service (AKS) is...

Sources:
AKS_Guide.pdf
Page 12
```

---

## Empty State

When no conversation exists:

```text
Welcome to KnowledgeOS

Ask questions about your knowledge base.

[ Ask Anything... ]
```

---

## Chat Input

Position:

```text
Bottom Center
```

Behavior:

* Enter sends message
* Question appears in chat history
* Assistant response appears underneath
* Sources appear below answer

---

# Right Utility Panel

Width:

```text
320px – 380px
```

Contains:

1. Metrics
2. Upload Files
3. Process Files
4. Files Table

---

# Metrics Section

Move current dashboard metrics to the top-right corner.

Metrics:

* Files Uploaded
* Processed Files
* Pending Files
* Total Size

---

## Design

Reduce card size significantly.

Use compact widgets.

Example:

```text
┌───────────┐
│ Files     │
│ 124       │
└───────────┘

┌───────────┐
│ Processed │
│ 117       │
└───────────┘

┌───────────┐
│ Pending   │
│ 7         │
└───────────┘

┌───────────┐
│ Size      │
│ 8.2 GB    │
└───────────┘
```

Arrange as:

```text
2 x 2 Grid
```

---

# Upload Files Section

Position:

Below Metrics

---

## Remove Drag & Drop

Remove entire drag-and-drop upload area.

Remove:

```text
Drag & Drop Files Here
```

completely.

---

## Upload Button

Replace with:

```text
[ Upload Files ]
```

Requirements:

* Multiple file upload
* Native file picker
* Compact shadcn button

---

# Upload Progress

Remove the upload preview section.

Remove:

```text
Azure.pdf       100%
Research.pdf     55%
Notes.docx       80%
...
```

Do not display uploaded files in a temporary upload list.

This section consumes unnecessary space.

---

## Replacement

After upload show only:

```text
12 Files Selected
```

or

```text
124 Files Uploaded
```

Optional:

```text
Uploading Files...
```

with a single compact progress indicator.

---

# Process Files Button

Position:

Directly below Upload Files button.

Example:

```text
[ Upload Files ]

[ Process Files ]
```

Behavior remains unchanged.

---

# Files Section

Keep the Files Table.

The file table remains the primary file management view.

---

## File Table

Display:

| File Name | Type | Size | Uploaded | Status |
| --------- | ---- | ---- | -------- | ------ |

Example:

| Azure.pdf | PDF | 12 MB | Today | Completed |
| Notes.docx | DOCX | 1 MB | Today | Queued |

---

## Status Badges

Keep current status colors:

| Status      | Color  |
| ----------- | ------ |
| Uploaded    | Gray   |
| Queued      | Blue   |
| Extracting  | Orange |
| Normalizing | Purple |
| Completed   | Green  |
| Failed      | Red    |

---

## File Table Behavior

Requirements:

* Scrollable
* Sortable (future)
* Filterable (future)

Do NOT remove this section.

Only remove upload preview rows.

---

# Component Structure

```text
components/

├── sidebar/
│   ├── Sidebar.tsx
│   ├── ProjectList.tsx
│   └── NewProjectDialog.tsx
│
├── chat/
│   ├── ChatWindow.tsx
│   ├── ChatMessage.tsx
│   ├── AssistantMessage.tsx
│   ├── SourceList.tsx
│   └── ChatInput.tsx
│
├── right-panel/
│   ├── MetricsPanel.tsx
│   ├── UploadFilesButton.tsx
│   ├── ProcessFilesButton.tsx
│   └── FileTable.tsx
│
├── dashboard/
│   └── ProjectHeader.tsx
│
└── shared/
    ├── EmptyState.tsx
    └── LoadingState.tsx
```

---

# Final Deliverable

Frontend should contain:

✅ Sidebar Navigation

✅ New Project Modal

✅ Project Header

✅ ChatGPT-style Chat Interface

✅ Bottom Chat Input

✅ Answer + Sources Display

✅ Compact Metrics Cards (Top Right)

✅ Upload Files Button

✅ Process Files Button

✅ File Status Table

✅ Status Badges

✅ No Drag & Drop Upload Area

✅ No Upload Preview List

✅ Clean Enterprise Knowledge Assistant UI

The chat experience should be the primary focus, while file management remains accessible in the right-side utility panel.
