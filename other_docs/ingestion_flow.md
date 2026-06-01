┌─────────────────────────────┐

│ 1. Create Project           │

└──────────────┬──────────────┘

               │

               ▼

┌─────────────────────────────┐

│ 2. Auto Create Collection   │

│    (Backend Internal)       │

└──────────────┬──────────────┘

               │

               ▼

┌─────────────────────────────┐

│ 3. Upload Files             │

│                             │

│ Documents                   │

│ Images                      │

│ Audio                       │

│ Video                       │

└──────────────┬──────────────┘

               │

               ▼

┌─────────────────────────────┐

│ 4. Generate SHA256 Hash     │

└──────────────┬──────────────┘

               │

               ▼

┌─────────────────────────────┐

│ 5. Store Original File      │

│    MinIO                    │

└──────────────┬──────────────┘

               │

               ▼

┌─────────────────────────────┐

│ 6. Store Metadata           │

│    MongoDB                  │

│                             │

│ Status = Uploaded           │

└──────────────┬──────────────┘

               │

               ▼

┌─────────────────────────────┐

│ 7. User Clicks              │

│    "Process Files"          │

└──────────────┬──────────────┘

               │

               ▼

┌─────────────────────────────┐

│ 8. Hash Lookup              │

│    Duplicate Check          │

└──────────────┬──────────────┘

               │

      ┌────────┴─────────┐

      │ Duplicate ?      │

      └───────┬──────────┘

              │

      YES     │      NO

              │

              ▼

 ┌──────────────────────┐

 │ Reuse Existing Data  │

 │ Associate Project    │

 │ Status = Completed   │

 └──────────────────────┘

              OR

              ▼

┌─────────────────────────────┐

│ 9. Queue Router             │

└──────────────┬──────────────┘

               │

               ▼

 ┌─────────────┬─────────────┬─────────────┐

 │ Document    │ Vision      │ Audio/Video │

 │ Queue       │ Queue       │ Queue       │

 └──────┬──────┴──────┬──────┴──────┬──────┘

        │             │             │

        ▼             ▼             ▼

====================================================

A. DOCUMENT PIPELINE

====================================================

PDF

DOCX

DOC

PPTX

XLSX

TXT

MD

        ↓

Document Extraction

(PyMuPDF,

python-docx,

python-pptx,

openpyxl)

        ↓

Normalization

        ↓

Normalized Content

====================================================

B. IMAGE PIPELINE

====================================================

PNG

JPG

JPEG

WEBP

TIFF

        ↓

OCR Extraction

        ↓

Vision Analysis

Generate:

• Image Description

• Diagram Description

• Drawing Description

• Object Information

        ↓

Normalization

        ↓

Normalized Content

====================================================

C. AUDIO PIPELINE

====================================================

MP3

WAV

AAC

M4A

        ↓

Whisper

Speech → Text

        ↓

Transcript

        ↓

Normalization

        ↓

Normalized Content

====================================================

D. VIDEO PIPELINE

====================================================

MP4

MOV

MKV

AVI

        ↓

Audio Extraction

        ↓

Whisper

Speech → Text

        ↓

Transcript

        ↓

(Optional Future)

Frame Extraction

        ↓

Normalization

        ↓

Normalized Content

====================================================

COMMON KNOWLEDGE PREPARATION PIPELINE

====================================================

Normalized Content

        ↓

1. Metadata Extraction

• File Name

• File Type

• Author

• Language

• Created Date

• Modified Date

        ↓

2. Structure Extraction

• Sections

• Headings

• Tables

• Figures

• Images

• Page Numbers

        ↓

3. Recursive Chunking

Chunk Size     : 800 Tokens

Chunk Overlap  : 100 Tokens

        ↓

4. Metadata Enrichment

Document Metadata

• Project ID

• Document ID

• File Type

Section Metadata

• Section Name

• Heading

• Page Number

Chunk Metadata

• Chunk ID

• Parent Section

• Source Information

        ↓

5. Parent-Child Mapping

Project

   ↓

Document

   ↓

Section

   ↓

Chunk

        ↓

====================================================

PARALLEL INDEX CREATION

====================================================

BRANCH A - VECTOR INDEX

Chunk

   ↓

Embedding Generation

Model:

bge-small-en-v1.5

   ↓

Vector Embeddings

   ↓

Qdrant

BRANCH B - BM25 INDEX

Chunk

   ↓

Tokenization

   ↓

BM25 Index Creation

   ↓

Typesense

====================================================

KNOWLEDGE BASE READY

====================================================

Stored Outputs:

✓ Original Files (MinIO)

✓ Extracted Content (MongoDB)

✓ Metadata (MongoDB)

✓ Parent-Child Relationships (MongoDB)

✓ Vector Embeddings (Qdrant)

✓ BM25 Index (Typesense)

✓ Searchable Knowledge Base

✓ Ready for Phase-2 Retrieval