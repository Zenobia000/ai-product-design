import type { CSSProperties } from 'react'

export function Figma({ size = 16, style }: { size?: number; style?: CSSProperties }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={style}>
      <path d="M5 5.5A3.5 3.5 0 0 1 8.500 2H12v7H8.500A3.500 3.500 0 0 1 5 5.500zM12 2h3.500a3.500 3.500 0 1 1 0 7H12zM12 12.500a3.500 3.500 0 1 1 7 0 3.500 3.500 0 1 1-7 0zM5 19.500A3.500 3.500 0 0 1 8.500 16H12v3.500a3.500 3.500 0 1 1-7 0zM5 12.500A3.500 3.500 0 0 1 8.500 9H12v7H8.500A3.500 3.500 0 0 1 5 12.500z" />
    </svg>
  )
}
