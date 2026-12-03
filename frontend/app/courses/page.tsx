import { getJson } from '@/lib/api';
import Link from 'next/link';
type Course={id:string;title:string;description:string;credits:number;level:string;likes:number};
export default async function CoursesPage() {
 const courses=await getJson<Course[]>('/courses');
 return <main><h1>Courses</h1>{courses.map(c=><article key={c.id}><h2><Link href={`/courses/${c.id}`}>{c.title}</Link></h2><p>{c.description}</p><small>{c.credits} credits · {c.level} · {c.likes} likes</small></article>)}</main>;
}
