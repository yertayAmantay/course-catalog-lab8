import { apiUrl } from '@/lib/api';
export type GraphQLError = { message: string; path?: (string | number)[] };
export class GraphQLRequestError extends Error {
  constructor(public errors: GraphQLError[]) {
    super(errors.map(e => e.message).join('; '));
    this.name = 'GraphQLRequestError';
  }
}
export async function gql<T>(query: string, variables?: Record<string, unknown>): Promise<T> {
  const res = await fetch(`${apiUrl()}/graphql`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ query, variables }), cache: 'no-store',
  });
  if (!res.ok) throw new Error(`API error: ${res.status}`);
  const body: { data: T | null; errors?: GraphQLError[] } = await res.json();
  if (body.errors?.length) throw new GraphQLRequestError(body.errors);
  if (body.data === null || body.data === undefined) throw new Error('GraphQL response has no data');
  return body.data;
}
