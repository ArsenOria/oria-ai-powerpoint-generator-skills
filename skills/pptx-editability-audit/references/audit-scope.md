# Audit scope

Run with Python 3.9 or newer.

```sh
python3 -B scripts/audit_pptx.py /path/to/candidate.pptx
```

The audit follows package relationships and slide IDs to preserve presentation order. The JSON summarizes visible native object indicators and local media relationships. It reads the named package locally. [Microsoft PresentationML structure](https://learn.microsoft.com/en-us/office/open-xml/presentation/structure-of-a-presentationml-document)

| Category | Observed slide-local content |
| --- | --- |
| `native-indicators` | Native text, shapes, tables, or chart objects, with no detected pictures or unknown objects |
| `mixed` | Native indicators plus pictures or unknown objects |
| `raster-only` | Recognized embedded raster pictures, including a direct raster background |
| `vector-picture-only` | Vector picture references, including SVG with a raster fallback |
| `unknown` | Unresolved, unsupported, empty, or combined picture types requiring inspection |

Text counts reflect shapes containing visible text runs. Explicit hidden objects, fully transparent text runs, fully transparent images, and directly positioned shapes beyond the slide bounds are omitted. Chart counts require an internal chart part. Embedded media type comes from package content-type declarations. Layer occlusion, shape locks, chart data editability, automatic fields, and styles inherited from masters or layouts require manual review. View actual renders and compare factual content to the approved brief.
