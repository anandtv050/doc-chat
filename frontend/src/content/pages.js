/**
 * The public, indexable pages: their search-engine tags and their copy. The app renders from
 * this, and prerender.js writes each page's HTML, sitemap and JSON-LD from it.
 * Adding a page: add it here and to PUBLIC_PAGES in app/core/pages.py (a test compares them).
 */
export const SITE_URL = 'https://docchat.co-mate.tech'

const CTA = { label: 'Upload your PDF', to: '/pdf' }

const steps = (ask) => [
  { title: 'Upload your PDF', text: 'Drop the file in the box above and sign in with Google. docchat reads it page by page.' },
  { title: 'Ask a question', text: ask },
  { title: 'Check the page', text: 'Every answer shows page numbers. Select one and the PDF beside the chat jumps to that page.' },
]

const DIFFERENCE = {
  h2: 'Answers you can check',
  paragraphs: [
    'docchat shows the page behind each answer and opens your PDF there, next to the chat. You read the original wording yourself instead of taking a summary on trust. If the answer is not in the passages it finds, it says so.',
  ],
}

export const HOME = {
  path: '/',
  title: 'docchat: Chat with PDF and get page citations',
  description: 'Upload a PDF, ask a question and get an answer with the page it came from. Select the page number and the document opens right there.',
  h1: 'Get answers from your documents.',
  lede: 'Pick a tool. Every answer points to where it came from.',
  faqs: [
    { q: 'What is docchat?', a: 'A web app that answers questions about your PDF and shows the page each answer came from.' },
    { q: 'Is docchat free?', a: 'The free plan covers 1 document and 1 question. Plus ($5 a month) and Pro ($12 a month) raise the limits; paid plans are coming soon.' },
    { q: 'Which files can I use today?', a: 'PDF files with selectable text. Scanned pages without a text layer cannot be read yet.' },
    { q: 'Are my documents private?', a: 'Your files are private to your account and are never used for training.' },
  ],
}

export const HOW_IT_WORKS = {
  path: '/how-it-works',
  title: 'How docchat works: citations, privacy, pricing',
  description: 'How docchat reads a PDF, cites the page behind each answer, handles your files and privacy, and what the Free, Plus and Pro plans include.',
  h1: 'How docchat works',
  faqs: [
    { q: 'How does docchat find an answer?', a: 'It splits your PDF into passages by page, finds the passages closest to your question, and writes an answer from those passages only.' },
    { q: 'What do the page numbers mean?', a: 'They are positions in the PDF file, starting at 1. They can differ from numbers printed on the page, for example after a cover or a table of contents.' },
    { q: 'What do the plans include?', a: 'Free: 1 document and 1 question. Plus, $5 a month: 300 questions and 20 documents a month. Pro, $12 a month: 1000 questions and 100 documents a month. Paid plans are coming soon.' },
    { q: 'Can docchat be wrong?', a: 'Yes. Search can miss a passage and the model can misread one. Open the cited page before you rely on an answer.' },
  ],
}

export const LANDINGS = [
  {
    path: '/chat-with-pdf',
    link: 'Chat with PDF',
    title: 'Chat with PDF: answers with page numbers | docchat',
    description: 'Chat with a PDF and see the page behind every answer. Select a citation and the document jumps to that page. Free to try.',
    h1: 'Chat with PDF and see the page behind every answer',
    lede: 'Ask a long document a plain question. Get a short answer and the page to check it on.',
    stepsTitle: 'How to chat with a PDF',
    steps: steps('Type it the way you would ask a colleague, such as “What is the notice period?” or “Which risks does this list?”'),
    sections: [
      DIFFERENCE,
      {
        h2: 'What it is good for',
        paragraphs: [
          'Reading a contract, a manual, a policy or a report usually means hunting for one detail among dozens of pages. Searching with Ctrl+F only works when you know the exact word the author used. Here you ask in your own words, and the search looks for meaning as well as matching terms.',
          'It works best on questions with a definite answer somewhere in the text: a date, an amount, a rule, a definition, a condition. For questions that need every page weighed at once, such as counting each mention of a term, read the document yourself.',
        ],
      },
      {
        h2: 'Before you upload',
        paragraphs: [
          'The PDF needs selectable text; scanned images cannot be read yet. The free plan takes one file of up to 25 MB and 50 pages, with one question. Each chat covers one document.',
        ],
      },
    ],
    faqs: [
      { q: 'Can I chat with a PDF for free?', a: 'Yes. The free plan covers 1 document and 1 question. Paid plans with higher limits are coming soon.' },
      { q: 'Do I need an account?', a: 'Yes, you sign in with Google before the file is uploaded, so your document stays private to you.' },
      { q: 'What happens if the answer is not in the PDF?', a: 'docchat tells you it could not find it rather than filling the gap from general knowledge.' },
      { q: 'Can it read scanned PDFs?', a: 'Not yet. The file needs a text layer. If you can select words in your PDF viewer, it should work.' },
      { q: 'Is my PDF used to train AI?', a: 'No. Your documents are never used for training. Passages relevant to your question are sent to Azure OpenAI to write the answer.' },
    ],
    ctaTitle: 'Ask your PDF something',
  },
  {
    path: '/summarize-pdf-with-page-numbers',
    link: 'Summarize PDF with page numbers',
    title: 'Summarize a PDF with page numbers | docchat',
    description: 'Get a short PDF summary where each point carries a page number. Select it to read the original page beside the summary.',
    h1: 'Summarize a PDF with page numbers',
    lede: 'A short overview of your document, with a page reference on each point so you can go straight to the source.',
    stepsTitle: 'How to get a summary with page references',
    steps: steps('Type “Summarize this document”. You get what it is and its main topics, each with a page number.'),
    sections: [
      {
        h2: 'A summary you can trace back',
        paragraphs: [
          'Most summaries ask you to trust them. A page number beside each point turns the summary into a map of the document: skim the topics, select the one you care about, and the PDF opens at that page beside the chat.',
          'This helps when you have to decide what to read closely, such as a long report before a meeting or a policy update you only partly care about.',
        ],
      },
      {
        h2: 'What the summary covers, and what it does not',
        paragraphs: [
          'docchat builds the overview from passages taken across the whole document, not only the opening pages. It is an outline of the main topics, not a page-by-page digest. In a long file, a short section or a single clause can be left out.',
          'When a detail matters, ask about it directly. A specific question searches the document for that point and cites where it was found.',
        ],
      },
      {
        h2: 'Before you upload',
        paragraphs: [
          'Use a PDF with selectable text. The free plan takes one file of up to 25 MB and 50 pages, with one question, and the summary counts as that question.',
        ],
      },
    ],
    faqs: [
      { q: 'Does the summary include page numbers?', a: 'Yes. Points in the summary cite the page they came from, and each page number opens that page.' },
      { q: 'Can I choose the length?', a: 'There is no length setting. The summary is kept short; ask a follow-up question for depth, within your plan’s question limit.' },
      { q: 'Why are the page numbers different from the printed ones?', a: 'docchat counts pages of the PDF file from 1. Covers and contents pages often shift printed numbering.' },
      { q: 'Does it read every page of a long PDF for the summary?', a: 'No. It samples passages spread across the document, so treat it as an overview and verify anything important.' },
      { q: 'Can it summarize a scanned document?', a: 'Not yet. Scanned images without a text layer cannot be read.' },
    ],
    ctaTitle: 'Summarize your document',
  },
  {
    path: '/ask-questions-employee-handbook',
    link: 'Ask your employee handbook',
    title: 'Ask questions about your employee handbook',
    description: 'Upload an employee handbook PDF, ask about leave, notice or expenses, and jump to the page that says so.',
    h1: 'Ask questions about your employee handbook',
    lede: 'Find the rule about leave, notice or expenses without reading the whole handbook, then read the exact page.',
    stepsTitle: 'How to search a handbook by asking',
    steps: steps('Ask what you need to know: “How many days of annual leave do I get?” or “What is the probation period?”'),
    sections: [
      DIFFERENCE,
      {
        h2: 'Questions worth asking',
        paragraphs: ['Handbooks spread one topic over several sections, so ask narrowly:'],
        list: [
          'How much notice do I have to give if I resign?',
          'Can unused leave be carried into next year?',
          'Which expenses need approval in advance?',
          'What is the process for reporting a complaint?',
          'When do benefits start for a new joiner?',
        ],
      },
      {
        h2: 'Use the answer as a pointer',
        paragraphs: [
          'A handbook is often only part of the picture. Your contract, local law or a later update may say something different. Open the cited page, check the wording and any exceptions around it, and ask HR when the decision matters. docchat does not give legal advice.',
          'Check that you are allowed to upload the handbook if your employer treats it as confidential. Your files are private to your account and are never used for training.',
        ],
      },
    ],
    faqs: [
      { q: 'Will it tell me my exact leave balance?', a: 'No. It can only report what the handbook says. Your balance lives in your employer’s HR system.' },
      { q: 'What if the handbook does not cover my question?', a: 'docchat says it could not find the answer. Ask HR or check for a separate policy document.' },
      { q: 'Can I upload several policy documents at once?', a: 'Not yet. Each chat covers one PDF.' },
      { q: 'How large can the handbook be?', a: 'The free plan reads up to 50 pages and 25 MB. Plus reads up to 300 pages and Pro up to 1000; paid plans are coming soon.' },
      { q: 'Can my employer see my questions?', a: 'Your account is private to you, and docchat has no connection to your employer. Answers you rate may be reviewed by us to improve the product.' },
    ],
    ctaTitle: 'Ask your handbook',
  },
  {
    path: '/ask-questions-lease-agreement',
    link: 'Ask your lease agreement',
    title: 'Ask questions about your lease agreement',
    description: 'Upload a lease PDF and ask about rent, deposit, notice or repairs. Each answer links to the page so you can read the clause.',
    h1: 'Ask questions about your lease agreement',
    lede: 'Find the clause on rent, deposit, notice or repairs, and read it on the page it sits on.',
    stepsTitle: 'How to check a lease by asking',
    steps: steps('Ask in plain words: “When can the rent go up?” or “Who pays for repairs?”'),
    sections: [
      DIFFERENCE,
      {
        h2: 'Clauses people look for',
        paragraphs: ['Leases are dense, and the answer you need is often worded in legal terms you would not search for:'],
        list: [
          'How much is the deposit and when is it returned?',
          'How much notice ends the tenancy?',
          'Is there a break clause, and when can it be used?',
          'Are pets or subletting allowed?',
          'What fees apply to late rent?',
        ],
      },
      {
        h2: 'Read the whole clause',
        paragraphs: [
          'One sentence in a lease can be changed by another several pages later: a definition, a schedule, a rider or an addendum. Use the page number to read the clause in full, and look for cross-references. Tenancy law where you live may override what the lease says.',
          'docchat helps you find text. It does not give legal advice. For a dispute or before signing something costly, talk to a lawyer or a tenant advice service.',
        ],
      },
    ],
    faqs: [
      { q: 'Can docchat tell me whether a clause is legal?', a: 'No. It reports what your document says. Whether a term is enforceable depends on the law where you live.' },
      { q: 'Does it work on a scanned, signed lease?', a: 'Only if the PDF has a text layer. A plain scan or photo cannot be read yet.' },
      { q: 'Can it compare my lease with another one?', a: 'Not yet. Each chat covers one PDF.' },
      { q: 'Who can see the lease I upload?', a: 'Your files are private to your account and are never used for training. Passages relevant to your question are sent to Azure OpenAI to write the answer.' },
      { q: 'What does it cost?', a: 'The free plan covers 1 document and 1 question. Plus is $5 and Pro $12 a month; paid plans are coming soon.' },
    ],
    ctaTitle: 'Check your lease',
  },
  {
    path: '/research-paper-qa-with-citations',
    link: 'Research paper Q&A',
    title: 'Research paper Q&A with page citations | docchat',
    description: 'Ask a research paper about its method, data or limits, and open the cited page to confirm the wording before you quote it.',
    h1: 'Research paper Q&A with page citations',
    lede: 'Question a paper about its method, results and limits, and confirm each answer on the page.',
    stepsTitle: 'How to question a paper',
    steps: steps('Ask what you want from the paper: “How large was the sample?” or “What limitations do the authors state?”'),
    sections: [
      {
        h2: 'Page citations, not reference lists',
        paragraphs: [
          'The citations here point into the paper you uploaded: they tell you which page an answer came from, and selecting one opens that page beside the chat. That makes it quick to confirm a figure or a claim before you repeat it.',
          'docchat does not search the literature, build bibliographies or format references. It answers from your one PDF.',
        ],
      },
      {
        h2: 'Useful questions for a first pass',
        paragraphs: ['Use them to decide whether a paper deserves a full read:'],
        list: [
          'What question does the study set out to answer?',
          'Which dataset or participants were used?',
          'What was the main result, with numbers?',
          'How does it say it differs from earlier work?',
          'What do the authors list as future work?',
        ],
      },
      {
        h2: 'Know the limits',
        paragraphs: [
          'Answers come from the text layer of the PDF. Values that exist only inside a figure are not read, and tables or equations can lose their layout when turned into text. Check numbers against the page itself.',
          'The free plan takes one paper of up to 50 pages and 25 MB, with one question.',
        ],
      },
    ],
    faqs: [
      { q: 'Can I quote an answer in my own work?', a: 'Quote the paper, not the answer. Open the cited page and copy the authors’ wording from there.' },
      { q: 'Does it read figures and charts?', a: 'No. It reads text. Captions and surrounding discussion are read if they are selectable text.' },
      { q: 'Can I ask across several papers?', a: 'Not yet. Each chat covers one PDF.' },
      { q: 'Does it make up references?', a: 'Page numbers it was not given are removed from answers. The answer itself can still be wrong, so check the page.' },
      { q: 'Can I use a preprint or a thesis?', a: 'Yes, any PDF with selectable text within your plan’s page limit.' },
    ],
    ctaTitle: 'Question your paper',
  },
  {
    path: '/chatpdf-alternative',
    link: 'ChatPDF alternative',
    title: 'ChatPDF alternative: an honest comparison | docchat',
    description: 'docchat compared with ChatPDF: what each states it offers, where ChatPDF does more today, and who docchat suits.',
    h1: 'A ChatPDF alternative, compared honestly',
    lede: 'docchat is a smaller, simpler tool for asking one PDF questions with page citations. Here is how it differs.',
    stepsTitle: 'How docchat works',
    steps: steps('Ask one clear question about the document and get a short answer with its pages.'),
    sections: [
      {
        h2: 'Side by side',
        paragraphs: ['ChatPDF details are what chatpdf.com stated on 1 January 2027. Products change, so check its site for current terms.'],
        table: {
          head: ['', 'docchat', 'ChatPDF'],
          rows: [
            ['Clickable page citations', 'Yes', 'Yes'],
            ['File types', 'PDF only', 'PDF, Word, PowerPoint, Markdown, text'],
            ['Several files in one chat', 'Not yet', 'Yes'],
            ['Free use', '1 document and 1 question', '2 documents every day'],
            ['Start without an account', 'No (Google sign-in)', 'Yes'],
          ],
        },
      },
      {
        h2: 'When ChatPDF is the better choice',
        paragraphs: [
          'If you need Word or PowerPoint files, want one chat over several documents, want to try without signing in, or need more free use, choose ChatPDF. It does more of those today.',
        ],
      },
      {
        h2: 'What docchat offers',
        paragraphs: [
          'A deliberately plain screen: your PDF on one side, the conversation on the other, and a page number that jumps to the source. docchat’s paid prices are $5 a month for Plus (300 questions, 20 documents) and $12 a month for Pro (1000 questions, 100 documents). Those plans are coming soon and cannot be bought yet.',
          'ChatPDF is a separate company’s product. docchat is not affiliated with it.',
        ],
      },
    ],
    faqs: [
      { q: 'Is docchat the same as ChatPDF?', a: 'No. They are separate products from separate teams. Both answer questions about PDFs.' },
      { q: 'Does docchat have more free use than ChatPDF?', a: 'No. docchat’s free plan is 1 document and 1 question, which is less than ChatPDF states for its free plan.' },
      { q: 'Do both show page citations?', a: 'Yes. ChatPDF states that it has clickable citations too. Try both on the same file and compare the answers with the pages.' },
      { q: 'Can I move my ChatPDF history to docchat?', a: 'No. There is no import. Upload the PDF again in docchat.' },
      { q: 'Are my documents used for training in docchat?', a: 'No. Your documents are never used for training.' },
    ],
    ctaTitle: 'Try it on your own file',
  },
].map((page) => ({ ...page, cta: CTA }))

export const PAGES = [HOME, HOW_IT_WORKS, ...LANDINGS]
