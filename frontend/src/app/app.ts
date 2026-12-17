import { Component } from '@angular/core';
import { AiChatComponent } from './features/ai-chat/ai-chat.component';
import { DocumentUploadComponent } from './features/document-upload/document-upload.component';

@Component({
  imports: [AiChatComponent, DocumentUploadComponent],
  selector: 'app-root',
  styleUrl: './app.css',
  templateUrl: './app.html',
})
export class App {
}
