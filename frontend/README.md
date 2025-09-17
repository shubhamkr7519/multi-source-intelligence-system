# Finance Intelligence Chat System - Frontend

A React-based frontend application providing an intuitive interface for the Finance Intelligence Chat System, designed specifically for financial professionals and stakeholders.

## Features

### Core Functionality

- **Multi-Modal Chat Interface**: Simple chat, document-based RAG, and web search modes
- **Role-Based UI**: Tailored interface for different user roles (Product Lead, Tech Lead, Compliance Lead, Bank Alliance Lead)
- **Document Management**: Drag-and-drop upload with real-time processing status
- **Web Intelligence**: URL input for website analysis and theme detection
- **Real-Time Updates**: Live chat responses with source attribution
- **Responsive Design**: Mobile-first design with adaptive layouts

### User Experience

- **Intuitive Navigation**: Clear information architecture with role-based insights
- **Real-Time Feedback**: Loading states, progress indicators, and notifications
- **Source Attribution**: Shows which documents and websites informed responses
- **Conversation History**: Persistent chat history with search capabilities
- **Theme Integration**: Payment integration suggestions based on website analysis

## Technology Stack

- **React 18**: Modern React with hooks and functional components
- **Vanilla JavaScript**: Core functionality without heavy frameworks
- **CSS3**: Modern styling with responsive design
- **HTML5**: Semantic markup for accessibility
- **Font Awesome**: Icon library for consistent UI elements

## Project Structure

```
frontend/
├── src/
│   ├── components/
│   │   └── ThemeDetectionModal.js # Theme analysis modal
│   ├── pages/
│   │   ├── Login.js              # Authentication page
│   │   └── PerplexityChat.js     # Main chat interface
│   ├── services/
│   │   └── api.js               # Backend API integration
│   ├── App.js                   # Main application component
│   ├── index.js                 # Application entry point
│   └── index.css                # Global styles
├── public/
│   └── index.html               # HTML template
├── package.json                 # Dependencies and scripts
└── README.md                    # This file
```

## Installation & Setup

### Docker Setup (Recommended)

```bash
# From project root
docker-compose up --build
```

### Local Setup

1. **Prerequisites**
   - Node.js 16+
   - npm or yarn

2. **Install Dependencies**
   ```bash
   npm install
   ```

3. **Environment Configuration**
   ```bash
   # Create .env file
   REACT_APP_API_URL=http://localhost:8000/api/v1
   ```

4. **Start Development Server**
   ```bash
   npm start
   ```

5. **Build for Production**
   ```bash
   npm run build
   ```

## User Interface

### Main Chat Interface

The primary interface provides:

- **Chat Input**: Multi-line text input with mode selection
- **Response Display**: Formatted responses with source attribution
- **Mode Selection**: Toggle between simple, document, and web search modes
- **Role Selection**: Choose user role for tailored responses
- **Document Upload**: Drag-and-drop file upload with progress tracking

### Role-Based Features

#### Product Lead
- Focus on market insights and user metrics
- Business intelligence and trend analysis
- Product performance data visualization

#### Tech Lead
- System architecture and performance metrics
- Technical documentation and code analysis
- Infrastructure monitoring capabilities

#### Compliance Lead
- Regulatory document processing
- Audit trail and compliance reporting
- Risk assessment tools and insights

#### Bank Alliance Lead
- Financial document analysis
- Partnership data and metrics
- Banking integration insights

### Document Management

- **Upload Interface**: Drag-and-drop with file type validation
- **Processing Status**: Real-time updates during document processing
- **Document List**: View all uploaded documents with metadata
- **Search and Filter**: Find documents quickly by name or type

### Web Intelligence

- **URL Input**: Website URL input with validation
- **Theme Analysis**: Visual display of website themes and color schemes
- **Payment Integration**: Suggestions for payment system customization
- **Content Extraction**: Full website content analysis

## API Integration

The frontend integrates with the backend through a comprehensive API layer:

### Authentication
- JWT token management
- User session handling
- Role-based access control

### Chat API
- Real-time message sending and receiving
- Conversation history management
- Source attribution display

### Document API
- File upload with progress tracking
- Document metadata display
- Document management operations

### Search API
- Semantic search across all sources
- Temporal filtering capabilities
- Cross-source search results

## State Management

The application uses React's built-in state management:

```javascript
// Main application state
const [user, setUser] = useState(null);
const [chatHistory, setChatHistory] = useState([]);
const [documents, setDocuments] = useState([]);
const [currentMode, setCurrentMode] = useState('simple');
const [userRole, setUserRole] = useState('user');
```

## Responsive Design

### Mobile-First Approach
- Optimized for mobile devices with touch-friendly interfaces
- Adaptive layouts that work across all screen sizes
- Gesture support for mobile interactions

### Breakpoints
- Mobile: < 768px
- Tablet: 768px - 1024px
- Desktop: > 1024px

## Security Features

- **JWT Authentication**: Secure token-based authentication
- **Input Validation**: Client-side validation and sanitization
- **HTTPS Ready**: Secure communication protocols
- **XSS Protection**: Input sanitization and output encoding

## Performance Optimizations

- **Code Splitting**: Lazy loading of components where appropriate
- **Memoization**: Optimized re-rendering with React.memo
- **Bundle Optimization**: Minimized bundle size
- **Caching**: Intelligent data caching strategies

## Accessibility

- **WCAG Compliance**: Follows accessibility guidelines
- **Keyboard Navigation**: Full keyboard support
- **Screen Reader Support**: Proper ARIA labels and semantic HTML
- **Color Contrast**: Accessible color schemes

## Browser Support

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## Development

### Available Scripts

```bash
npm start          # Start development server
npm run build      # Build for production
npm test           # Run tests
npm run eject      # Eject from Create React App
```

### Code Quality

- ESLint for code linting
- Prettier for code formatting
- Consistent coding standards

## Deployment

### Docker
```bash
docker build -t finance-frontend .
docker run -p 3000:3000 finance-frontend
```

### Production Build
```bash
npm run build
# Serve the build folder with nginx or similar
```

### Environment Variables

```bash
REACT_APP_API_URL=http://localhost:8000/api/v1
REACT_APP_WS_URL=ws://localhost:8000
```

## Troubleshooting

### Common Issues

1. **API Connection Error**
   - Check REACT_APP_API_URL is correct
   - Verify backend is running

2. **Authentication Issues**
   - Clear localStorage and try again
   - Check JWT token expiration

3. **File Upload Problems**
   - Check file size limits
   - Verify file type is supported

4. **Build Errors**
   - Clear node_modules and reinstall
   - Check Node.js version compatibility

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is licensed under the MIT License.

---

Built with React and modern web technologies for the financial industry.