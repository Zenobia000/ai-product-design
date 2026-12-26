import { ConfirmDialog } from "./Dialog";
import type { ReactNode } from "react";
import { usd } from "../time";

type Props = {
  title: string;
  confirm: string;
  basis: string[];
  unverified: string[];
  next: string;
  costLimitUsd?: number | undefined;
  busy?: boolean;
  children?: ReactNode;
  onConfirm(): void;
  onClose(): void;
};

/** 再次確認（採用概念書、選方案開始修改、結案）。MVP 沒有登入，不寫人名。 */
export function ConfirmDecision({ title, confirm, basis, unverified, next, costLimitUsd, busy = false, children, onConfirm, onClose }: Props) {
  return (
    <ConfirmDialog title={title} confirm={confirm} cancel="先不要" busy={busy} onConfirm={onConfirm} onClose={onClose}>
      <h3>依據</h3>
      {basis.length ? <ul>{basis.map((x) => <li key={x}>{x}</li>)}</ul> : <p>沒有列出依據。</p>}
      <h3>還沒驗證的事</h3>
      {unverified.length ? <ul>{unverified.map((x) => <li key={x}>{x}</li>)}</ul> : <p>沒有列出未驗證的事。</p>}
      <h3>接下來</h3>
      <p>{next}{costLimitUsd !== undefined && `（花費上限 ${usd(costLimitUsd)}）`}</p>
      {children}
    </ConfirmDialog>
  );
}
