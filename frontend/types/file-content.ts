import type { FileStatus } from "@/types";

export interface FileExtractedContent {
  file_id: string;
  file_name: string;
  status: FileStatus;
  content: string;
}
