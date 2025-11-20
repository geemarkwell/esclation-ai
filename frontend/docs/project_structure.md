# Project Structure & Best Practices

This document outlines the architectural patterns, responsibilities, and best practices for the SwiftAI Frontend codebase.

## Core Architecture Principles

### 1. Separation of Concerns
- **Routes** (`app/routes/`) handle only routing logic and component orchestration
- **Hooks** (`app/hooks/`) contain all business logic and API interactions
- **Components** follow atomic design principles with clear responsibility boundaries

### 2. No Business Logic in Routes
Routes should be thin orchestration layers that:
- Import and compose organisms/molecules/atoms
- Handle route-level state management (URL params, navigation)
- Pass data between components via props
- **NEVER** contain API calls, complex business logic, or data transformations

**Example**: `app/routes/view-document.$documentId.tsx`
```tsx
// ✅ Good: Route handles orchestration only
export default function DocumentViewer() {
  const { documentId } = useParams()
  const navigate = useNavigate()
  const { fields: extractedFields } = useExtractions() // Hook handles business logic

  return (
    <div>
      <ViewDocumentHeader /> {/* Organism handles its own logic */}
      <PDFDocument />        {/* Molecule with specific responsibility */}
      <ExtractedFieldsViewer fields={extractedFields} />
    </div>
  )
}
```

## Directory Structure & Responsibilities

### `/app/routes/`
**Purpose**: Route orchestration and layout composition
**Responsibilities**:
- Handle URL parameters and navigation
- Compose page layouts using organisms/molecules/atoms
- Manage route-level state (page state, not business state)
- Handle authentication guards via Remix loaders

**Anti-patterns**:
- Direct API calls
- Complex data transformations
- Business logic implementation

### `/app/hooks/`
**Purpose**: Business logic and API integration layer
**Responsibilities**:
- All API interactions using axios clients
- Data transformation and mapping
- State management for business entities
- Error handling and loading states
- Caching and optimization logic

**Naming Convention**: `use[Entity][Action].ts|tsx`
- `useGetCaregivers.tsx` - Fetch caregivers data
- `useDeleteClient.ts` - Delete client operations
- `useCreateShift.ts` - Create shift functionality

**Hook Structure Pattern**:
```tsx
export function useGetEntity() {
  const [data, setData] = useState<EntityType[]>([])
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const fetchData = useCallback(async () => {
    setIsLoading(true)
    setError(null)
    try {
      const response = await axiosClient.get('/endpoint')
      const mappedData = transformApiData(response.data)
      setData(mappedData)
      return mappedData
    } catch (err: any) {
      setError(err.response?.data?.message || 'Network Error')
      throw err
    } finally {
      setIsLoading(false)
    }
  }, [])

  return { data, isLoading, error, refetch: fetchData }
}
```

### `/app/utils/` - API Clients
**Purpose**: HTTP client configuration and request interceptors

#### `axiosClient.tsx`
- **Primary API client** for SwiftAI backend
- Uses `VITE_SWIFTAI_API_URL` environment variable
- Automatic Bearer token injection from sessionStorage
- Public endpoint exclusions for auth flows

#### `axonaAIv1Client.tsx`
- **Legacy API client** for Eye API integration
- Uses `VITE_EYE_API_URL` environment variable
- Separate token management for legacy endpoints

### `/app/components/` - Atomic Design
**Purpose**: Last-generation component architecture, deprecated and never to be used in new code!
**Structure**:
```
components/
├── atoms/          # Basic building blocks (buttons, inputs, labels)
├── molecules/      # Simple component combinations
├── organisms/      # Complex, feature-complete components
└── layouts/        # Page layout templates
```

**Responsibilities by Level**:
- **Atoms**: Pure UI components with no business logic
- **Molecules**: Simple compositions, minimal local state
- **Organisms**: Feature-complete components that use hooks for business logic
- **Layouts**: Page structure templates

### `/app/v2/` - Version 2 Components
**Purpose**: Next-generation component architecture
**Structure**: Follows atomic design with enhanced patterns
- Context providers for complex state management
- Tenoo-specific business modules
- Enhanced utility functions

## API Integration Best Practices

### 1. Use Appropriate Client
```tsx
// ✅ For SwiftAI backend
import axiosClient from '~/utils/axiosClient'

// ✅ For legacy Eye API
import axonaAIv1Client from '~/utils/axonaAIv1Client'
```

### 2. Error Handling Pattern
```tsx
try {
  const response = await axiosClient.get('/endpoint')
  return response.data
} catch (err: any) {
  const message = err?.response?.data?.message || err?.message || 'Default error message'
  setError(message)
  throw new Error(message)
}
```

### 3. Data Transformation
Always transform API responses to match frontend types:
```tsx
const mappedData = apiData.map((item: ApiType): FrontendType => ({
  id: item.id,
  displayName: `${item.firstName} ${item.lastName}`,
  // Transform and normalize data structure
}))
```

### 4. Loading States
Provide comprehensive loading and error states:
```tsx
return {
  data,
  isLoading,
  error,
  refetch,           // Allow manual refresh
  mutate,            // For optimistic updates
}
```

## Component Communication Patterns

### 1. Props Down, Events Up
```tsx
// Parent passes data down, receives events up
<ChildComponent
  data={data}
  onAction={handleAction}
  loading={isLoading}
/>
```

### 2. Context for Complex State
Use React Context for deeply nested component trees:
```tsx
// In v2/context/
export const FeatureContext = createContext<FeatureState>()

// Provider wraps component tree
<FeatureProvider>
  <ComplexFeatureTree />
</FeatureProvider>
```

### 3. Custom Hooks for Reusable Logic
Extract reusable patterns into custom hooks:
```tsx
function useDocumentViewer(documentId: string) {
  // Reusable document viewing logic
  return { document, loading, error, actions }
}
```

## File Naming Conventions

### Routes
- `kebab-case` for route segments
- Dynamic segments: `$paramName`
- Nested routes: `parent.child.tsx`

### Components
- `PascalCase` for component files
- Match component name: `UserProfile.tsx` exports `UserProfile`

### Hooks
- `camelCase` starting with `use`
- Descriptive action: `useGetUsers.ts`, `useCreateDocument.ts`

### Types
- `PascalCase` for type definitions
- Located in `/app/types/` by domain

## Environment Configuration

### Required Environment Variables
```bash
VITE_SWIFTAI_API_URL=https://api.swiftai.com
VITE_EYE_API_URL=https://legacy-api.example.com
```

### Access Pattern
```tsx
// ✅ Use import.meta.env for Vite
const apiUrl = import.meta.env.VITE_SWIFTAI_API_URL

// ❌ Don't use process.env in Vite
const apiUrl = process.env.VITE_SWIFTAI_API_URL
```

## Code Quality Guidelines

### 1. TypeScript
- Enable strict mode
- Define proper types for all API responses
- Use `satisfies` for type checking without widening

### 2. Error Boundaries
- Implement error boundaries at route level
- Provide meaningful fallback UI
- Log errors appropriately

### 3. Performance
- Use `useCallback` and `useMemo` appropriately
- Implement proper dependency arrays
- Consider code splitting for large components

### 4. Testing
- Unit tests for hooks and utility functions
- Integration tests for component interactions
- Mock API clients in tests

## Common Anti-patterns to Avoid

### ❌ Don't: Business Logic in Routes
```tsx
// Bad: Route contains API logic
export default function UsersPage() {
  const [users, setUsers] = useState([])

  useEffect(() => {
    axiosClient.get('/users').then(setUsers) // Business logic in route
  }, [])
}
```

### ✅ Do: Use Hooks for Business Logic
```tsx
// Good: Route uses hook
export default function UsersPage() {
  const { users, loading, error } = useGetUsers() // Hook handles logic

  return <UsersList users={users} loading={loading} />
}
```

### ❌ Don't: Direct API Calls in Components
```tsx
// Bad: Component makes API calls
function UserCard({ userId }: { userId: string }) {
  useEffect(() => {
    axiosClient.get(`/users/${userId}`) // Direct API call
  }, [userId])
}
```

### ✅ Do: Pass Data via Props
```tsx
// Good: Component receives data as props
function UserCard({ user }: { user: User }) {
  return <div>{user.name}</div>
}
```

This architecture ensures maintainable, scalable, and testable code by clearly separating concerns and establishing consistent patterns across the codebase.