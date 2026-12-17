import { Component, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { AiChatService } from '../../core/services/ai-chat.service';

@Component({
  selector: 'app-ai-chat',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './ai-chat.component.html',
  styleUrl: './ai-chat.component.scss',
})
export class AiChatComponent {
  question = '';
  readonly answer = signal('');
  readonly loading = signal(false);
  readonly error = signal('');

  constructor(private readonly aiChatService: AiChatService) {}

  get formattedAnswer(): string {
    return this.answer()
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;')
      .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
      .replace(/\r?\n/g, '<br>');
  }

  sendMessage(): void {
    const question = this.question.trim();
    if (!question || this.loading()) return;

    this.loading.set(true);
    this.answer.set('');
    this.error.set('');

    this.aiChatService.sendMessage(question).subscribe({
      next: (response) => {
        this.answer.set(response.answer);
        this.loading.set(false);
      },
      error: () => {
        this.error.set('Unable to contact the AI assistant. Please try again.');
        this.loading.set(false);
      },
    });
  }
}
