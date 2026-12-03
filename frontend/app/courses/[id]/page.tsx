import { getJson } from '@/lib/api';
type Course={id:string;title:string;description:string;credits:number;level:string;likes:number};
export default async function CoursePage({params}:{params:Promise<{id:string}>}){
 const {id}=await params;
 const c=await getJson<Course>(`/courses/${encodeURIComponent(id)}`);
 return <main><h1>{c.title}</h1><article><p>{c.description}</p><p>{c.credits} credits · {c.level} · {c.likes} likes</p></article></main>;
}
