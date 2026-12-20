// The signed-in user's roles for a test: vi.mock("@shared/frappe", mockBoot)
// with `state` from vi.hoisted(() => ({ roles: [...] })).
export async function mockBoot(
  original: () => Promise<typeof import("@shared/frappe")>,
  state: { roles: string[] },
) {
  const actual = await original();
  return {
    ...actual,
    boot: {
      ...actual.boot,
      get session() {
        return {
          user: "ada@example.com",
          full_name: "Ada",
          roles: state.roles,
          user_type: "System User",
        };
      },
    },
  };
}
