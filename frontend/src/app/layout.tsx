import type { Metadata } from 'next'
import { Inter } from 'next/font/google'
import './globals.css'
import ClientAuthProvider from './ClientAuthProvider'
import ChatPopupWrapper from '@/components/ChatPopupWrapper';

const inter = Inter({ subsets: ['latin'] })

export const metadata: Metadata = {
  title: 'Todo Full-Stack Web Application',
  description: 'A full-stack todo application with authentication and task management',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body className={inter.className}>
        <ClientAuthProvider>
          {children}

          {/* Chat Popup Wrapper - will render the floating button and popup */}
          <ChatPopupWrapper />
        </ClientAuthProvider>
      </body>
    </html>
  )
}