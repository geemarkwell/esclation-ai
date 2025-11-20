# Anti-pattern: “Everything Everywhere” — SwiftAI Frontend

This document demonstrates a **toxic frontend layout** where separation of concerns, strict typing, and predictable data flow are ignored. It serves as a cautionary example.

---

## What this anti-pattern does

* Routes do API calls, heavy data transformation, and side effects.
* Components fetch their own data and mutate global state.
* Hooks duplicate logic, return raw `any`, and leak implementation details.
* Multiple axios clients mixed without clear boundaries; tokens read directly via `process.env` or `localStorage`.
* `app/components/` contains business logic and network code, with inconsistent file names.
* No TypeScript strictness, no error boundaries, lots of `any` and `// @ts-ignore`.
* Globals (singletons) replace predictable dependency injection and context.

---

## File layout (anti-pattern)

```
app/
├── routes/
│   ├── view-document.$documentId.tsx    # API, transform, caching
│   └── users.tsx                        # heavy logic + navigation
├── components/
│   ├── DocumentViewer.tsx               # fetches document + updates global store
│   └── UserCard.tsx                     # contains axios calls
├── hooks/
│   ├── useApi.ts                        # monolithic, returns any
│   └── useFetchAndCache.ts              # duplicates logic
├── utils/
│   ├── axiosClient.tsx                  # mutated at runtime
│   └── legacyClient.tsx                 # mixed conventions
└── v2/
    └── ... (copy of v1 logic)
```

---

## Concrete examples

### 1) Route doing everything

```tsx
// app/routes/view-document.$documentId.tsx
import axios from '~/utils/axiosClient'
export default function ViewDocumentRoute() {
  const { documentId } = useParams()
  const [doc, setDoc] = useState<any>(null)
  const [fields, setFields] = useState<any>(null)

  useEffect(() => {
    axios.get(`/documents/${documentId}`)
      .then(res => {
        const flattened = flattenResponse(res.data)
        setDoc(flattened)
        localStorage.setItem('lastDoc', JSON.stringify(flattened))
        axios.post('/analytics/see', { id: documentId })
      })
      .catch(e => console.error('Network', e))
  }, [documentId])

  return <div>{doc ? <PDFDocument file={doc.pdf} /> : 'Loading...'}</div>
}
```

### 2) Component calling API & mutating global state

```tsx
// app/components/DocumentViewer.tsx
import axonaAIv1Client from '~/utils/axonaAIv1Client'
import globalStore from '~/utils/globalStore'

export function DocumentViewer({ id }: { id: string }) {
  const [page, setPage] = useState(0)

  useEffect(() => {
    axonaAIv1Client.get(`/meta/${id}`).then(res => {
      globalStore.lastMeta = res.data
      setPage(res.data.defaultPage ?? 0)
    })
  }, [id])

  function handleExtract() {
    axonaAIv1Client.post(`/extract/${id}`, { page }).then(() => {
      window.location.href = `/results/${id}`
    })
  }

  return <button onClick={handleExtract}>Extract</button>
}
```

### 3) Monolithic hook returning `any`

```ts
// app/hooks/useApi.ts
import axiosClient from '~/utils/axiosClient'
export function useApi() {
  async function call(method: string, url: string, body?: any): Promise<any> {
    try {
      const resp = await (axiosClient as any)[method](url, body)
      return resp.data
    } catch (e) {
      throw e
    }
  }
  return { call }
}
```

### 4) Mixing environment access patterns

```ts
// app/utils/axiosClient.tsx
import axios from 'axios'
const client = axios.create({ baseURL: process.env.VITE_SWIFTAI_API_URL })
client.interceptors.request.use(cfg => {
  cfg.headers.Authorization = `Bearer ${localStorage.getItem('token')}`
  return cfg
})
export default client
```

### 5) Ignoring types & error boundaries

```ts
// scattered across the codebase
// @ts-ignore
const x: any = getData()
```

---

## Symptoms of this anti-pattern

* Large, hard-to-test components.
* Many `useEffect` hooks doing similar network work in routes & components.
* Inconsistent API response shapes across the app.
* Flaky navigation due to direct `window.location` usage.
* Secrets exposed or misconfigured environment variables.
* Merge conflicts on axios/auth logic.
* Slow CI tests due to integration-heavy coverage needed.

---

## Detection checklist

* [ ] Routes contain `axios`/`fetch` calls.
* [ ] Components call external APIs or mutate global state.
* [ ] Hooks return `any` or duplicate HTTP logic.
* [ ] Multiple axios clients used for similar endpoints.
* [ ] `process.env` used in client code.
* [ ] Missing route-level error boundaries.
* [ ] Use of `// @ts-ignore` or `any` types in logic-heavy files.

---

## Quick remediation plan

1. Move API calls → typed hooks (`useDocument`, `useExtractedFields`).
2. Keep routes thin — orchestration only.
3. Components = presentational; accept typed props, no network calls.
4. Centralize axios clients; hide them behind typed service functions.
5. Type everything; enable `strict`; remove `any` and `// @ts-ignore`.
6. Add error boundaries at the route level.
7. Add CI rules to block direct network calls in routes/components.

---

## Bad → Good example

Bad:

```tsx
useEffect(() => {
  axiosClient.get('/users').then(r => setUsers(r.data.map(u => ({ id: u.id }))))
}, [])
```

Good:

```tsx
export function useGetUsers() {
  return useQuery(['users'], async () => {
    const resp = await userService.fetchUsers()
    return resp.map(mapToFrontendUser)
  })
}

const { data: users } = useGetUsers()
```

```
```
