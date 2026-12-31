/** "(page 1)", "(pages 15-16)", "(pages 3, 5 and 7)": the page chips say this instead. */
const CITATION = /[ \t]*[([](?:pages?|pp?\.)\s*\d+(?:\s*(?:[-–,&]|and)\s*(?:pages?\s*)?\d+)*[)\]]/gi

export const stripCitations = (text) => text.replace(CITATION, '').trim()
