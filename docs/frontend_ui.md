# KnowledgeOS — Phase 1 Frontend UI Requirements

Build the frontend UI for KnowledgeOS Phase 1 using **Next.js**, **TypeScript**, **TailwindCSS**, and **shadcn/ui**.

The UI should be clean, modern, and minimal — inspired by products like Notion, ChatGPT Projects, NotebookLM, Linear, and Perplexity.

> **Do NOT focus on mobile responsiveness in Phase 1.** The application should be optimized for desktop first.

---

## Overall Layout

Create a **two-panel layout**:

| Left (260px fixed sidebar) | Right (main content area) |
|---|---|
| Projects list, search, new project | Project Dashboard |

```
┌─────────────────────────────────────────────────────┐
│  Sidebar (260px)  │  Main Content Area               │
│                   │                                  │
│  Projects         │  Project Dashboard               │
│                   │                                  │
└─────────────────────────────────────────────────────┘
```

- Sidebar is **fixed** and **non-collapsible**
- Main content area displays the selected project

---

## Sidebar Requirements

The sidebar contains:

1. **Application logo / name** — `KnowledgeOS`
2. **New Project button** — positioned near top, clearly visible, opens a modal
3. **Project search box**
4. **Project list**

**Example:**

```
KnowledgeOS

[ + New Project ]

[ Search Projects... ]

Projects
📁 Azure Learning
📁 Research Papers
📁 DevOps Notes
📁 RAG Knowledge Base
```

The **active project** should be highlighted.

---

## New Project Modal

Triggered when the user clicks **"+ New Project"**.

**Modal contents:**

- Project Name (text input)
- Description (text input)
- **[ Create Project ]** button
- **[ Cancel ]** button

**After creation:**

- Project appears in the sidebar list
- Project becomes the selected/active project
- User is navigated to the new project's dashboard page

---

## Project Dashboard

When a project is selected, the main content area displays:

- **Project Name** (large heading)
- **Project Description** (subtext)

**Example:**

```
Azure Learning
All Azure learning documents and references.
```

---

## Project Statistics Card

Display a summary card with:

| Stat | Example Value |
|---|---|
| Files Uploaded | 12 |
| Processed Files | 10 |
| Pending Files | 2 |
| Total Size | 850 MB |

Use shadcn/ui **Card** components.

---

## Upload Files Section

Create a **large, prominent drag-and-drop upload zone**.

> Do NOT use only a small "+" icon. The upload area must be clearly visible and inviting.

**Upload zone layout:**

```
┌─────────────────────────────────────┐
│                                     │
│      Drag & Drop Files Here         │
│                                     │
│               OR                    │
│                                     │
│         [ Upload Files ]            │
│                                     │
└─────────────────────────────────────┘
```

**Supported formats:** PDF, DOCX, PPTX, XLSX, TXT, MD, Images, Audio, Video

Support selecting **multiple files** at once. No backend validation required for Phase 1.

---

## Upload Progress

After file selection, display an upload progress list for each file.

**Example:**

```
Azure.pdf        1.2 MB   ████████████████████  100%
Research.pdf     3.4 MB   ██████████░░░░░░░░░░   55%
DevOps.docx      800 KB   ████████████████░░░░   80%
```

Show per file:
- Filename
- File size
- Upload percentage (progress bar)

---

## File List Section

Below the upload area, display a table of all uploaded files.

**Table columns:**

| File Name | Type | Size | Uploaded | Status |
|---|---|---|---|---|
| Azure.pdf | PDF | 12 MB | Today | Uploaded |
| AKS.pdf | PDF | 8 MB | Today | Queued |
| Notes.docx | DOCX | 1 MB | Today | Completed |

---

## Status Badges

Use colored badges for file status:

| Status | Color |
|---|---|
| Uploaded | Gray |
| Queued | Blue |
| Extracting | Orange |
| Normalizing | Purple |
| Completed | Green |
| Failed | Red |

---

## Process Files Button

Place a **"Process Files"** button above the file table.

**Behavior:**

- **Disabled** when no files have been uploaded
- **Enabled** when one or more uploaded files exist

> Phase 1: frontend-only. No backend integration required.

---

## Empty State

When no project is selected, show a centered empty state screen:

```
        Welcome to KnowledgeOS

  Create a project or upload documents
         to get started.

         [ Create Project ]
```

---

## Design Requirements

**Use:**
- `shadcn/ui` components
- TailwindCSS utility classes
- Lucide Icons

**Style guidelines:**
- Modern SaaS aesthetic
- Clean spacing
- Professional, enterprise-ready appearance

**Avoid:**
- Fancy gradients
- Overly colorful design
- Dashboard clutter

**Preferred UI components:**
- Cards
- Tables
- Badges
- Dialogs / Modals
- Progress bars

---

## Component Structure

Organize into reusable components:

```
components/
├── sidebar/
│   ├── Sidebar.tsx
│   ├── ProjectList.tsx
│   └── NewProjectDialog.tsx
│
├── upload/
│   ├── UploadDropzone.tsx
│   ├── UploadProgress.tsx
│   └── ProcessFilesButton.tsx
│
├── files/
│   ├── FileTable.tsx
│   └── StatusBadge.tsx
│
└── dashboard/
    ├── ProjectHeader.tsx
    └── ProjectStats.tsx
```

---

## Deliverable

A polished **frontend prototype** with:

- [x] Sidebar navigation with project list
- [x] New project creation modal
- [x] Project dashboard (name + description)
- [x] Project statistics card
- [x] Drag-and-drop upload zone
- [x] Upload progress indicators
- [x] File status table with colored badges
- [x] Process Files button (enabled/disabled logic)
- [x] Empty state screen
