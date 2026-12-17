import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { DocumentService, UploadResponse } from '../../core/services/document.service';

@Component({
  selector: 'app-document-upload',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './document-upload.component.html',
  styleUrl: './document-upload.component.scss',
})
export class DocumentUploadComponent {
  selectedFile?: File;
  message = '';
  loading = false;

  constructor(private readonly documentService: DocumentService) {}

  onFileSelected(event: Event): void {
    const input = event.target as HTMLInputElement;
    this.selectedFile = input.files?.[0];
    this.message = '';
  }

  upload(): void {
    if (!this.selectedFile || this.loading) return;

    this.loading = true;
    this.documentService.uploadDocument(this.selectedFile).subscribe({
      next: (response: UploadResponse) => {
        this.message = `${response.message}. Chunks created: ${response.chunks_created}`;
        this.loading = false;
      },
      error: () => {
        this.message = 'Upload failed. Check that the backend is running and the PDF is valid.';
        this.loading = false;
      },
    });
  }
}
