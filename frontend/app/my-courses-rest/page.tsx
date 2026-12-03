import { getJson } from '@/lib/api';
type Student={id:number;name:string;email:string};
type Enrollment={id:number;courseId:string};
type Course={id:string;title:string;credits:number;level:string};
export default async function MyCoursesRestPage() {
  const [student,enrollments]=await Promise.all([getJson<Student>('/students/2'),getJson<Enrollment[]>('/students/2/enrollments')]);
  const courses=await Promise.all(enrollments.map(e=>getJson<Course>(`/courses/${encodeURIComponent(e.courseId)}`)));
  return <main><span className="tag">REST · {2+courses.length} requests · 2 rounds</span><h1>My courses: {student.name}</h1><section>{courses.map(course=><article key={course.id}><h2>{course.title}</h2><p>{course.credits} credits · Level: {course.level}</p></article>)}</section></main>;
}
