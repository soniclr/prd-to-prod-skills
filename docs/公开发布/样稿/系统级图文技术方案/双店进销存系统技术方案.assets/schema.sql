-- 双店进销存 · PostgreSQL 16 新空库建表示例，仅供教学，不可直接用于生产迁移。
-- 约束检查单行的合法取值和引用关系。应用负责鉴权、加锁、核对旧状态与版本、
-- 更新版本和时间、跨行对账，并确保回执、明细与审计只追加。
BEGIN;

CREATE TABLE store (
    id text PRIMARY KEY,
    name text NOT NULL,
    version bigint NOT NULL DEFAULT 1 CHECK (version > 0)
);

-- 应用先用 upper(btrim(输入值)) 统一商品编码，数据库拒绝未归一的写入。
CREATE TABLE product (
    sku text PRIMARY KEY CHECK (sku <> '' AND sku = upper(btrim(sku))),
    name text NOT NULL,
    unit text NOT NULL,
    enabled boolean NOT NULL DEFAULT true,
    version bigint NOT NULL DEFAULT 1 CHECK (version > 0)
);

CREATE TABLE balance (
    store_id text REFERENCES store(id),
    sku text REFERENCES product(sku),
    available integer NOT NULL DEFAULT 0 CHECK (available >= 0),
    held integer NOT NULL DEFAULT 0 CHECK (held >= 0),
    PRIMARY KEY (store_id, sku)
);

-- 一单一个商品。退货时应用锁定原单，核实原单是同店同商品的销售单，并核对累计退货量。
CREATE TABLE doc (
    id text PRIMARY KEY,
    type text NOT NULL CHECK (type IN ('PURCHASE', 'TRANSFER', 'SALE', 'RETURN')),
    store_id text NOT NULL REFERENCES store(id),
    dest_id text REFERENCES store(id) CHECK (dest_id <> store_id),
    sku text NOT NULL REFERENCES product(sku),
    parent_id text REFERENCES doc(id) CHECK (parent_id <> id),
    qty integer NOT NULL CHECK (qty > 0),
    received integer NOT NULL DEFAULT 0 CHECK (received BETWEEN 0 AND qty),
    resolution text CHECK (resolution IN ('SUPPLEMENT', 'LOSS')),
    reason text,
    supplier text,
    snapshot jsonb NOT NULL CHECK (jsonb_typeof(snapshot) = 'object'),
    created_by text NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    version bigint NOT NULL DEFAULT 1 CHECK (version > 0),
    state text NOT NULL,
    CHECK ((type = 'TRANSFER') = (dest_id IS NOT NULL)),
    CHECK ((type = 'RETURN') = (parent_id IS NOT NULL)),
    CHECK (resolution IS NULL OR (type = 'TRANSFER' AND state = 'DONE')),
    CHECK (CASE type
        WHEN 'PURCHASE' THEN
            (state IN ('OPEN', 'CANCELLED') AND received = 0)
            OR (state = 'DONE' AND received = qty)
        WHEN 'TRANSFER' THEN
            (state IN ('DRAFT', 'IN_TRANSIT', 'CANCELLED') AND received = 0)
            OR (state = 'PENDING' AND received < qty)
            OR (state = 'DONE' AND received = qty AND resolution IS DISTINCT FROM 'LOSS')
            OR (state = 'DONE' AND received < qty AND resolution IS NOT DISTINCT FROM 'LOSS'
                AND nullif(btrim(reason), '') IS NOT NULL)
        ELSE state = 'DONE' AND received = 0
    END)
);

-- 每次请求先重新鉴权，再开启事务。按本人和指令键调用 pg_advisory_xact_lock，
-- 在下一条语句查询成功回执。同键同内容返回原结果，内容不同则拒绝。
-- 首次执行按固定顺序锁定商品、单据和余额。单据、余额、回执、明细与成功审计一并提交。
CREATE TABLE receipt (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    actor_id text NOT NULL,
    command_key text NOT NULL,
    payload jsonb NOT NULL,  -- 规范化请求，含类型、目标、版本和业务参数
    target_id text NOT NULL, -- 目标可能是门店、商品或单据，不设单表外键
    result jsonb NOT NULL CHECK (jsonb_typeof(result) = 'object'),
    created_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (actor_id, command_key),
    CHECK (jsonb_typeof(payload) = 'object'
        AND nullif(payload ->> 'type', '') IS NOT NULL
        AND (payload ->> 'target_id') IS NOT DISTINCT FROM target_id
        AND jsonb_typeof(payload -> 'version') IS NOT DISTINCT FROM 'number')
);

-- 调拨收货示例：西店可售 +4，在途 -5，待核 +1。销退以 sold_delta 的正负区分。
CREATE TABLE entry (
    receipt_id uuid REFERENCES receipt(id),
    line_no integer CHECK (line_no > 0),
    store_id text NOT NULL,
    sku text NOT NULL,
    doc_id text REFERENCES doc(id), -- 重新启用商品时，留存转可售可以不关联单据
    business_day date NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    available_delta integer NOT NULL DEFAULT 0,
    held_delta integer NOT NULL DEFAULT 0,
    transit_delta integer NOT NULL DEFAULT 0,
    pending_delta integer NOT NULL DEFAULT 0,
    loss_delta integer NOT NULL DEFAULT 0,
    inbound_delta integer NOT NULL DEFAULT 0,
    sold_delta integer NOT NULL DEFAULT 0,
    PRIMARY KEY (receipt_id, line_no),
    FOREIGN KEY (store_id, sku) REFERENCES balance(store_id, sku),
    CHECK (available_delta::bigint + held_delta + transit_delta + pending_delta + loss_delta
           = inbound_delta::bigint - sold_delta)
);

CREATE TABLE audit (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    receipt_id uuid REFERENCES receipt(id),
    actor_id text NOT NULL,
    role text NOT NULL,
    action text NOT NULL,
    target_id text NOT NULL,
    outcome text NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX doc_store_state ON doc (store_id, state, updated_at DESC);
CREATE INDEX doc_dest_state ON doc (dest_id, state, updated_at DESC) WHERE dest_id IS NOT NULL;
CREATE INDEX doc_returns ON doc (parent_id) WHERE parent_id IS NOT NULL;
CREATE INDEX entry_store_day ON entry (store_id, business_day, sku);
CREATE INDEX entry_doc ON entry (doc_id) WHERE doc_id IS NOT NULL;
CREATE INDEX audit_target ON audit (target_id, created_at DESC);
CREATE INDEX audit_receipt ON audit (receipt_id) WHERE receipt_id IS NOT NULL;

COMMIT;
