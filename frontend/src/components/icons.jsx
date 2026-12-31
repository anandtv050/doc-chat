function Icon({ children, size = 22 }) {
  return (
    <svg viewBox="0 0 24 24" width={size} height={size} fill="none" stroke="currentColor"
      strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      {children}
    </svg>
  )
}

export const PdfIcon = () => <Icon><path d="M6 3h8l4 4v14H6z" /><path d="M14 3v4h4" /><path d="M9 13h6M9 17h6" /></Icon>
export const SummaryIcon = () => <Icon><path d="M4 6h16M4 12h10M4 18h13" /></Icon>
export const TableIcon = () => <Icon><rect x="4" y="4" width="16" height="16" rx="2" /><path d="M4 10h16M10 4v16" /></Icon>
export const RowsIcon = () => <Icon><path d="M4 7h16M4 12h16M4 17h16" /></Icon>
export const FilesIcon = () => <Icon><path d="M8 4h11v12H8z" /><path d="M5 8v12h11" /></Icon>
export const ConnectIcon = () => <Icon><circle cx="6" cy="12" r="2.5" /><circle cx="18" cy="6" r="2.5" /><circle cx="18" cy="18" r="2.5" /><path d="M8.2 11l7.6-4M8.2 13l7.6 4" /></Icon>
export const UploadIcon = ({ size }) => <Icon size={size}><path d="M12 16V5M7 10l5-5 5 5" /><path d="M5 19h14" /></Icon>
export const ArrowIcon = () => <Icon><path d="M5 12h14M13 6l6 6-6 6" /></Icon>
export const SendIcon = () => <Icon><path d="M12 19V5M6 11l6-6 6 6" /></Icon>
export const ThumbUpIcon = () => <Icon size={18}><path d="M7 11v9H4v-9zM7 11l4-7c1.500 0 2.5 1 2.500 2.500V9h5a2 2 0 0 1 2 2.300l-1.200 7a2 2 0 0 1-2 1.700H7" /></Icon>
export const ThumbDownIcon = () => <Icon size={18}><path d="M7 13V4H4v9zM7 13l4 7c1.500 0 2.500-1 2.500-2.500V15h5a2 2 0 0 0 2-2.300l-1.200-7a2 2 0 0 0-2-1.700H7" /></Icon>
