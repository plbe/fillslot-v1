export const SHOWCASE_MODE = process.env.NEXT_PUBLIC_SHOWCASE_MODE === "true";

const defaultRepoUrl = "https://github.com/plbe/fillslot";
export const GITHUB_REPO_URL = process.env.NEXT_PUBLIC_GITHUB_REPO_URL?.trim() || defaultRepoUrl;
