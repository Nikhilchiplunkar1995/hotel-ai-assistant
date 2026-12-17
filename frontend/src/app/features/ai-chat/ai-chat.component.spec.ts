import { provideHttpClient } from '@angular/common/http';
import { provideHttpClientTesting, HttpTestingController } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { AiChatComponent } from './ai-chat.component';

describe('AiChatComponent', () => {
  let httpTesting: HttpTestingController;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [AiChatComponent],
      providers: [provideHttpClient(), provideHttpClientTesting()],
    }).compileComponents();
    httpTesting = TestBed.inject(HttpTestingController);
  });

  afterEach(() => {
    httpTesting.verify();
  });

  it('renders the answer returned by the chat API', async () => {
    const fixture = TestBed.createComponent(AiChatComponent);
    fixture.componentInstance.question = 'What is the cancellation policy?';
    fixture.componentInstance.sendMessage();

    const request = httpTesting.expectOne('http://localhost:8000/api/chat');
    expect(request.request.method).toBe('POST');
    request.flush({
      question: 'What is the cancellation policy?',
      context: 'Free cancellation up to 48 hours before check-in.',
      answer: '**Free cancellation** is allowed up to **48 hours** before check-in.',
    });

    await fixture.whenStable();
    fixture.detectChanges();

    const compiled = fixture.nativeElement as HTMLElement;
    expect(compiled.querySelector('.answer strong')?.textContent).toBe('Free cancellation');
    expect(compiled.querySelector('.answer strong:nth-of-type(2)')?.textContent).toBe('48 hours');
    expect(compiled.querySelector('.answer')?.textContent).toContain('before check-in.');
    expect(compiled.querySelector('[role="alert"]')).toBeNull();
  });

  it('renders response text as text rather than HTML', () => {
    const fixture = TestBed.createComponent(AiChatComponent);
    fixture.componentInstance.answer.set('<img src=x onerror=alert(1)>');
    fixture.detectChanges();

    const compiled = fixture.nativeElement as HTMLElement;
    expect(compiled.querySelector('.answer img')).toBeNull();
    expect(compiled.querySelector('.answer')?.textContent).toContain('<img src=x onerror=alert(1)>');
  });
});
