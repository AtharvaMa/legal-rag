# Legal RAG System - Frontend Documentation

## Overview

The Legal RAG System features a modern, responsive web interface built with vanilla HTML, CSS, and JavaScript. No build tools or frameworks required!

## Features

### 🎨 Design Features
- **Modern Gradient UI** - Beautiful purple gradient background with glassmorphism effects
- **Responsive Design** - Works seamlessly on desktop, tablet, and mobile devices
- **Smooth Animations** - Fade-in effects and hover transitions for better UX
- **Accessibility** - ARIA labels, keyboard navigation, and semantic HTML
- **Professional Typography** - Uses Inter for body text and Playfair Display for headings

### ✨ Functional Features
1. **Interactive Search**
   - Large textarea for entering legal questions
   - Real-time validation
   - Clear button to reset the form

2. **Example Questions**
   - Pre-loaded example questions as clickable chips
   - One-click to fill the search box
   - Helps users understand what to ask

3. **Loading States**
   - Animated spinner during search
   - Status messages for user feedback
   - Disabled buttons prevent duplicate submissions

4. **Rich Results Display**
   - Formatted answer with proper spacing
   - Source count badge
   - Expandable source cards with metadata

5. **Source Citations**
   - Case name, citation, page number
   - Relevance score for each source
   - Document ID for reference
   - Hover effects for better interactivity

6. **Error Handling**
   - Clear error messages
   - Connection failure detection
   - Helpful troubleshooting hints

## UI Components

### Header Section
```
⚖️ Legal RAG
Indian Legal Research Assistant
AI-powered search across Indian statutes and case law
```

### Example Questions Bar
Clickable chips for:
- Drink & Drive Offense
- Section 304A IPC
- Criminal Negligence
- Rights During Arrest

### Search Card
- Question textarea with placeholder
- "Search Legal Corpus" button (gradient design)
- "Clear" button (outline style)
- Status indicator (loading/success/error)

### Results Section
- Answer box with left border accent
- Formatted text with proper line breaks
- Source cards with:
  - Case name header
  - Relevance score badge
  - Citation metadata
  - Page numbers
  - Document IDs

## Color Scheme

```css
Primary: #1a237e (Deep Blue)
Secondary: #283593 (Indigo)
Accent: #ff6f00 (Orange)
Success: #2e7d32 (Green)
Error: #c62828 (Red)
Background Gradient: #667eea → #764ba2 (Purple)
```

## Responsive Breakpoints

- **Desktop**: > 768px (Full layout)
- **Tablet**: 600px - 768px (Adjusted spacing)
- **Mobile**: < 600px (Stacked layout, full-width buttons)

## API Integration

The frontend communicates with the backend via REST API:

### Endpoints Used

1. **POST /api/ask**
   ```json
   Request:
   {
     "query": "What are the consequences for drink and drive?"
   }

   Response:
   {
     "query": "...",
     "answer": "...",
     "sources": [
       {
         "document_id": "...",
         "case_name": "...",
         "citation": "...",
         "page": "...",
         "score": 0.945
       }
     ]
   }
   ```

### CORS Configuration
The backend is configured to accept requests from any origin for development:
```python
allow_origins=["*"]
```

For production, restrict to specific domains.

## Development

### Local Development Server

The frontend is served by FastAPI's `StaticFiles`:
```python
app.mount("/", StaticFiles(directory="frontend", html=True))
```

Access at: `http://localhost:8000`

### Live Reload (Optional)

For faster frontend-only development, use Live Server (VS Code extension):
1. Install "Live Server" extension in VS Code
2. Right-click `index.html` → "Open with Live Server"
3. Opens at `http://localhost:5500`
4. Auto-detects and uses backend at `http://localhost:8000`

### API Base URL Detection

The frontend automatically detects the environment:
```javascript
const apiBase = window.location.port === '5500' || window.location.port === '5501'
  ? 'http://127.0.0.1:8000'  // Live Server development
  : '';                       // Production (same origin)
```

## Browser Support

- ✅ Chrome/Edge 90+
- ✅ Firefox 88+
- ✅ Safari 14+
- ✅ Opera 76+

## File Structure

```
frontend/
└── index.html    # Single-file application (HTML + CSS + JS)
```

## Customization

### Change Colors
Edit the `:root` CSS variables:
```css
:root {
  --primary-color: #1a237e;
  --secondary-color: #283593;
  --accent-color: #ff6f00;
  /* ... */
}
```

### Change Fonts
Update the Google Fonts import:
```html
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap" rel="stylesheet">
```

### Add More Examples
Edit the example chips section:
```html
<div class="example-chip" onclick="fillExample('Your question here')">
  Your Label
</div>
```

## Performance Optimizations

1. **Font Preloading**
   - Preconnect to Google Fonts
   - Reduces font loading time

2. **CSS Animations**
   - Hardware-accelerated transforms
   - 60fps smooth animations

3. **Minimal JavaScript**
   - No external libraries
   - Vanilla JS for fast load times

4. **Efficient DOM Updates**
   - Batch DOM manipulations
   - Use template literals for rendering

## Accessibility Features

- ✅ Semantic HTML (`header`, `main`, `section`, `form`)
- ✅ ARIA labels (`role="status"`, `aria-live="polite"`)
- ✅ Keyboard navigation support
- ✅ Focus states for interactive elements
- ✅ High contrast text (WCAG AA compliant)
- ✅ Responsive font sizes (clamp for fluid typography)

## Future Enhancements

Potential improvements:
- [ ] Dark mode toggle
- [ ] Search history
- [ ] Bookmark favorite answers
- [ ] Export results as PDF
- [ ] Voice input for questions
- [ ] Share results via link
- [ ] Multi-language support

---

**Built with ❤️ for legal research**
