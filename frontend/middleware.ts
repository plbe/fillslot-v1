import { NextResponse, type NextRequest } from "next/server";

const showcaseMode = process.env.NEXT_PUBLIC_SHOWCASE_MODE === "true";

export function middleware(request: NextRequest) {
  if (!showcaseMode) {
    return NextResponse.next();
  }

  const url = request.nextUrl.clone();
  url.pathname = "/login";
  url.searchParams.set("showcase", "1");
  return NextResponse.redirect(url);
}

export const config = {
  matcher: ["/dashboard/:path*", "/appointments/:path*", "/imports/:path*", "/waitlist/:path*", "/settings/:path*"],
};
