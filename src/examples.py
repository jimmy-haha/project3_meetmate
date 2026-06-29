"""Three fictional, de-identified example meetings for the demo.

All names/companies are made up. The transcripts deliberately mix Chinese and
English for one of them, are pure Chinese for another, and pure English for
the third — exercises the bilingual code paths end-to-end.
"""

from __future__ import annotations

from .models import CulturalContext, MeetingMeta, MeetingType

# ---------------------------------------------------------------------------

CONNECTED_CAR_SPRINT_PLANNING = """\
[Sprint Planning · Connected-Car Telematics · 2026-02-12]

Lukas (PO, Munich): Morning everyone. 这次 sprint 我们要 lock down 后端的 OTA pipeline。
Yifan (Tech Lead, Shanghai): 没问题。OTA 这边我们已经把 S3 bucket 的权限拆开了,
  staging 和 prod 现在是分开的 IAM role.
Lukas: Good. Klaus 在德国侧那边的 firmware signing 怎么样?
Klaus (Firmware, Munich): We finished signing key rotation last Friday. From
  this sprint on, every OTA bundle has to be signed with the new HSM-backed key.
  If the build server isn't updated, the firmware will refuse to flash.
Yifan: 行,那 build server 这边我让 Ming 周三之前升级好。
Ming (DevOps, Shanghai): 周三可能有点紧,周四前我保证搞定。
Lukas: Let's commit to Thursday. AI for Ming: upgrade build server to new HSM key by Feb 19.
Sara (PM, Berlin): Any blockers for the customer pilot in March?
Yifan: 我们还在等 legal 那边对数据出境合规的最终确认.
Lukas: Sara 你能 push 一下 legal 吗?
Sara: I'll chase Anna from legal today. Decision needed by next Monday.
Klaus: One more thing — we found a memory leak in the v3.2 firmware on
  the head unit. It only shows after ~30h continuous run. Severity is medium
  because reboots clear it, but we should still fix.
Yifan: 同意。我让 Ling 这个 sprint 排查,P1 处理。
Lukas: 好的,decision: 这次 sprint 把 OTA pipeline GA + memory leak fix 这两块作为 must-have.
  Customer pilot 的 go/no-go 我们下周一根据 legal 的回复再定。
Sara: Sounds good. Let's wrap.
"""


INSURANCE_TECH_REVIEW = """\
【保险系统 · 架构评审 · 2026-02-15】

王经理:今天主要评审一下新理赔系统的拆分方案。先请张工讲一下当前的瓶颈。
张工(架构师):目前最大的问题是理赔录入和审核共用一个数据库,
  每天上午 9 点到 10 点是高峰,数据库 CPU 经常打满。我们建议把审核服务拆出来,
  独立用一套读库,事件用 Kafka 推送。
李工(后端):我有疑问。Kafka 的运维成本不低,我们现在团队没人专门维护。
  能不能用 RabbitMQ 替代?
张工:RabbitMQ 在我们这个量级是够的,但是考虑到三年后业务量会翻三倍,Kafka 更稳。
王经理:这个我们决定一下,这个决策很重要。
  我倾向 Kafka,但是前提是要先做培训。运维同学下个月安排两次内部培训。
赵工(测试):那测试环境呢?现在测试环境的数据库是单机,Kafka 怎么测?
张工:我们计划申请新的测试集群,3 节点 Kafka + 2 节点 ZooKeeper。
  预算大概 8 万,需要走审批。
王经理:预算我来跟财务沟通,这周内有结果。
李工:另外,理赔规则引擎要不要这次一起重构?
张工:不建议。规则引擎重构风险大,这个 sprint 不动,等 Q2 再单独立项。
王经理:同意。今天的决议:
  1. 审核服务拆分,用 Kafka,预算 8 万,我来推审批。
  2. 规则引擎本期不动,Q2 立项。
  3. 运维培训下个月安排两次。
赵工:培训的事我跟运维主管对一下,这周给反馈。
"""


VENDOR_NEGOTIATION = """\
[Vendor Call · CloudHost Renewal Negotiation · 2026-02-18]

Maria (Buyer, our side): Thanks for joining, Tom. We're here to discuss the
  2026 renewal of our managed Kubernetes contract.
Tom (CloudHost Sales): Happy to be here. As you know, our list price went up
  12% this year, but for renewing customers we can offer 8%.
Maria: 8% is still a big jump. Our budget committee approved a flat renewal.
  Honestly, we have a competing quote from another provider at -3% from current.
Tom: Interesting. Can you share who?
Maria: I'm not at liberty to say. What I can tell you is that they're offering
  full migration support and a 99.95% SLA.
Tom: Let me think. If you commit to a 3-year term and add the premium support
  tier, I can probably get the increase down to 2%.
Maria: 3 years is too long. We can do 2 years max. And premium support — we
  don't really use it, our team handles tier 1 in-house. What about a credit
  pool instead?
Tom: Credit pool, like prepaid hours we can draw down? That's interesting.
  Let me check internally. I'd need to confirm with my director.
Maria: Sure. We need a final answer by Feb 28 because our procurement freeze
  starts March 1. If we miss that window, we have to wait until April.
Tom: Understood. I'll come back to you with a revised proposal by Feb 24.
  One more thing — we'd love a case study if we land this. Would you consider it?
Maria: We can discuss a case study once the contract is signed, not before.
Tom: Fair enough. Talk soon.
"""


# ---------------------------------------------------------------------------

EXAMPLES: dict[str, str] = {
    "Connected-Car Sprint Planning (中英混合)": CONNECTED_CAR_SPRINT_PLANNING,
    "保险系统技术评审 (纯中文)": INSURANCE_TECH_REVIEW,
    "Vendor Negotiation Call (English)": VENDOR_NEGOTIATION,
}

EXAMPLE_META: dict[str, MeetingMeta] = {
    "Connected-Car Sprint Planning (中英混合)": MeetingMeta(
        meeting_type=MeetingType.SPRINT_PLANNING,
        participants=["Lukas", "Yifan", "Klaus", "Ming", "Sara", "Ling"],
        language="bilingual",
        cultural_context=CulturalContext.ZH_DE,
        title="Connected-Car Sprint Planning",
        meeting_date="2026-02-12",
    ),
    "保险系统技术评审 (纯中文)": MeetingMeta(
        meeting_type=MeetingType.REVIEW,
        participants=["王经理", "张工", "李工", "赵工"],
        language="zh",
        cultural_context=CulturalContext.NONE,
        title="保险理赔系统拆分评审",
        meeting_date="2026-02-15",
    ),
    "Vendor Negotiation Call (English)": MeetingMeta(
        meeting_type=MeetingType.VENDOR,
        participants=["Maria", "Tom"],
        language="en",
        cultural_context=CulturalContext.NONE,
        title="CloudHost 2026 Renewal",
        meeting_date="2026-02-18",
    ),
}
