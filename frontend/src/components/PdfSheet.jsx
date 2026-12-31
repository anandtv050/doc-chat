import { useState } from 'react'
import { Page } from 'react-pdf'

import PageSkeleton from './PageSkeleton.jsx'

/** One page's drawing, with the skeleton over it until the canvas has something on it. */
export default function PdfSheet({ number, width }) {
  const [drawnWidth, setDrawnWidth] = useState(0) // a new width means drawing again
  const done = () => setDrawnWidth(width) // also on failure: then react-pdf shows its message

  return (
    <>
      <Page pageNumber={number} width={width} loading={null}
        renderTextLayer={false} renderAnnotationLayer={false}
        devicePixelRatio={Math.min(window.devicePixelRatio, 2)}
        onRenderSuccess={done} onRenderError={done} onLoadError={done} />
      {drawnWidth !== width && <div className="pdf-cover"><PageSkeleton page={number} /></div>}
    </>
  )
}
