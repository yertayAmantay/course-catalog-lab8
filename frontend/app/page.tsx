import Link from 'next/link';
export default function Home() {
  return <main><span className="tag">Advanced Web Technologies · Lab 8</span><h1>Course Catalog</h1><p>One database, two API interfaces. Compare identical student screens over REST and GraphQL.</p><article><h2>REST</h2><p>Two request rounds: student and enrollments, then course details.</p><Link href="/my-courses-rest">Open REST page →</Link></article><article><h2>GraphQL</h2><p>One nested query with exactly the requested fields.</p><Link href="/my-courses">Open GraphQL page →</Link></article></main>;
}
