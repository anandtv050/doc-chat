/** Every page is read; the server is now writing the suggested questions. */
export const isPreparing = (doc) =>
  doc.status === 'processing' && doc.page_count > 0 && doc.pages_done >= doc.page_count
