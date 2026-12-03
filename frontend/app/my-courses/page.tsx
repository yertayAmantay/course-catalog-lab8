import { gql } from '@/lib/graphql';
const MY_COURSES = `query MyCourses($id: ID!) { student(id: $id) { name enrollments { id course { title credits level } } } }`;
type MyCourses = { student: { name: string; enrollments: {id:string;course:{title:string;credits:number;level:string}}[] } | null };
export default async function MyCoursesPage() {
  const { student } = await gql<MyCourses>(MY_COURSES, {id:'2'});
  if (student === null) throw new Error('Student not found');
  return <main><span className="tag">GraphQL · 1 request · 1 round</span><h1>My courses: {student.name}</h1><section>{student.enrollments.map(({id,course})=><article key={id}><h2>{course.title}</h2><p>{course.credits} credits · Level: {course.level}</p></article>)}</section></main>;
}
