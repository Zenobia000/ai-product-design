/** P17 AI 修改介面中。MVP 不能中途停止，所以沒有停止鈕。 */
import { useMutation } from "@tanstack/react-query";
import { useEffect, useRef, useState } from "react";
import { useNavigate, useParams } from "react-router";
import { useProject } from "../../shared/api/queries";
import { ProjectShell } from "../../app/ProjectShell";
import { post } from "../../shared/api/client";
import type { Schemas } from "../../shared/api/types";
import { Button, DecisionCard, Dialog, EmptyState, LinkButton, Notice, ProgressCard, Skeleton, TextArea, ClosedNotice, useClosed } from "../../shared/ui";
import { ProjectPaused, gatePath, useDoc, useRefresh } from "./common";
import { failureText } from "./ProposalsPage";
import { useReread } from "../testing/useReread";

const STAGE = { editing: "正在修改", checking: "正在檢查", capturing: "正在拍前後畫面" } as const;
const TITLE: Record<Schemas["Revision"]["status"], string> = {
  running: "AI 修改介面中", needs_decision: "等你決定", completed: "修改完成", no_change: "這次沒有改動", paused_budget: "已暫停", failed: "修改沒有完成",
};

export function RevisingPage() {
  const { pid = "" } = useParams();
  const navigate = useNavigate();
  const refresh = useRefresh(pid);
  const closed = useClosed(pid);
  const query = useDoc<Schemas["Revision"][]>(pid, ["revisions"], "/iteration/revisions");
  const proposalQuery = useDoc<Schemas["ProposalSet"]>(pid, ["proposals"], "/iteration/proposals");
  const proposals = proposalQuery.data;
  const revision = [...(query.data ?? [])].sort((a, b) => a.created_at.localeCompare(b.created_at)).at(-1);
  const proposal = proposals?.proposals?.find((p) => p.id === revision?.proposal_id);
  useReread(pid, revision?.status === "running");
  const direct = revision?.source === "direct";
  const project = useProject(pid);
  const [noting, setNoting] = useState(false);
  const [note, setNote] = useState("");

  const redo = useMutation({
    // 直接寫說明的改版沒有方案可重送：專案重試會用原本的說明接著做
    mutationFn: (extra: string) => direct
      ? post<Schemas["Revision"]>(`/projects/${pid}/retry`, {})
      : post<Schemas["Revision"]>(`/projects/${pid}/iteration/proposals/${revision!.proposal_id}/select`,
        { base_version: revision!.base_version, ...(extra && { note: extra }) }),
    onSuccess: () => { setNoting(false); setNote(""); },
    onSettled: () => void refresh(),
  });

  // 只有停在這頁看著它改完，才自動前往結果。
  const watched = useRef(false);
  const done = revision?.status === "completed" && revision.to_version != null;
  useEffect(() => {
    if (revision?.status === "running") watched.current = true;
    else if (done && watched.current) void navigate(`/projects/${pid}/iteration/revisions/${revision!.to_version}`);
  }, [revision, done, navigate, pid]);

  const back = `/projects/${pid}/iteration/proposals`;
  const aside = closed ? <ClosedNotice />
    : revision?.status === "running"
    ? <Notice tone="info" title={`這一步不能中途停止。離開這頁也會繼續改，v${revision.base_version} 不受影響`} />
    : revision?.status === "paused_budget" ? <ProjectPaused pid={pid} />
    : revision?.status === "needs_decision" ? (
      <DecisionCard kind="decide" title="這次修改需要你先決定"
        primary={{ label: "前往決定", onClick: () => void gatePath(pid, revision.checkpoint_id).then((path) => navigate(`${path}?from=revising`)) }}>
        <p>AI 判斷這是新功能，要先重新確認範圍或風格。</p>
      </DecisionCard>
    ) : null;

  return (
    <ProjectShell title={revision ? TITLE[revision.status] : "改版進度"} aside={aside}>
      {({ connection }) => (
        <>
          {query.isPending && <Skeleton />}
          {query.isError && !project.isError && <Notice tone="warn" title="讀不到改版狀態" live="alert" actions={<Button small onClick={() => void query.refetch()}>再試一次</Button>} />}
          {query.data && !revision && <EmptyState title="還沒有進行中的改版" action={<LinkButton to={back} variant="primary">去選方案</LinkButton>} />}
          {revision && (
            <>
              {/* 方案重新產生後，先前改版用的方案不在目前這一組裡；清單讀不到就不猜 */}
              <p>
                {direct ? "照你寫的說明・" : proposal ? `照方案 ${proposal.label}「${proposal.title}」・` : proposalQuery.isPending ? "照方案（讀取中）・" : proposalQuery.isError ? "" : "照先前的方案・"}
                從 v{revision.base_version} 改起
              </p>
              {revision.status === "running" && <ProgressCard title={revision.stage ? STAGE[revision.stage] : "正在修改"} startedAt={revision.created_at} connection={connection} />}
              {revision.status === "no_change" && (
                <Notice tone="warn" title="這次沒有改到任何東西"
                  actions={!closed && (direct
                    ? <LinkButton to={`/projects/${pid}/discovery/prototype`}>回原型頁再寫一次</LinkButton>
                    : <><Button small onClick={() => setNoting(true)}>加註意見再改</Button><LinkButton to={back}>換另一案</LinkButton></>)}>
                  {revision.error && <p>{revision.error.message}</p>}
                  <p>{(revision.error?.code as string | undefined) === "not_applied"
                    ? `版本清單會多出一版，內容和 v${revision.base_version} 相同。`
                    : `目前仍是 v${revision.base_version}，沒有產生新版本。`}</p>
                </Notice>
              )}
              {revision.status === "failed" && (
                <Notice tone="bad" title="修改沒有完成" live="alert"
                  actions={!closed && <><Button small busy={redo.isPending} onClick={() => redo.mutate(revision.note ?? "")}>再試一次</Button>{!direct && <LinkButton to={back}>回方案比較</LinkButton>}</>}>
                  {revision.error && <p>{revision.error.message}</p>}
                  <p>v{revision.base_version} 沒有被改動。</p>
                </Notice>
              )}
              {done && <p><LinkButton to={`/projects/${pid}/iteration/revisions/${revision.to_version}`} variant="primary">看 v{revision.to_version} 的結果</LinkButton></p>}
              {redo.error && !noting && <Notice tone="bad" title={failureText(redo.error)!} live="alert" />}
              {direct ? (
                <>
                  <h2>{revision.status === "no_change" ? "你要求的修改（沒有改到）" : "你要求的修改"}</h2>
                  <p>{revision.note}</p>
                </>
              ) : (
                <>
                  <h2>{revision.status === "no_change" ? "原本要改的項目（都沒有改）" : "這次要改的項目"}</h2>
                  <ul>{revision.changes?.map((c) => <li key={c.text}>{c.text}</li>)}</ul>
                </>
              )}
            </>
          )}
          {noting && (
            <Dialog title="加註意見再改" size="sm" busy={redo.isPending} dirty={note !== ""} onClose={() => setNoting(false)} onSubmit={() => redo.mutate(note.trim())}
              footer={<><Button busy={redo.isPending} onClick={() => setNoting(false)}>取消</Button><Button type="submit" variant="primary" busy={redo.isPending}>再改一次</Button></>}>
              <TextArea label="希望這次怎麼改" value={note} onChange={(e) => setNote(e.target.value)} />
              {redo.error && <Notice tone="bad" title={failureText(redo.error)!} live="alert" level={3} />}
            </Dialog>
          )}
        </>
      )}
    </ProjectShell>
  );
}
