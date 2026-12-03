import type { ReactNode } from 'react';
import Link from 'next/link';
import './globals.css';
export const metadata = { title: 'Course Catalog | Lab 8', description: 'REST and GraphQL comparison' };
export default function RootLayout({children}: {children: ReactNode}) {
  return <html lang="en"><body><header><nav><Link href="/">Course Catalog</Link><Link href="/courses">Courses</Link><Link href="/my-courses-rest">My courses (REST)</Link><Link href="/my-courses">My courses (GraphQL)</Link></nav></header>{children}</body></html>;
}
