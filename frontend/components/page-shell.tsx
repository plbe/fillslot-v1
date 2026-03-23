"use client";

import { ReactNode } from "react";

import { Card, PageContainer } from "@/components/ui";

export function PageShell({ title, children }: { title: string; children: ReactNode }) {
  return (
    <PageContainer className="max-w-3xl" width="narrow">
      <Card className="fs-fade-up">
        <h1 className="text-2xl font-semibold text-slate-900">{title}</h1>
        <div className="mt-4">{children}</div>
      </Card>
    </PageContainer>
  );
}

