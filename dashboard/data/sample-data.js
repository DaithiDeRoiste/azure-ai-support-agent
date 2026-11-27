window.DASHBOARD_DATA = {
    "generated":  "export 2026-11-27T12:46:05Z",
    "tickets":  [
                    {
                        "PartitionKey":  "20261127",
                        "RowKey":  "okta-demo-2",
                        "category":  "account",
                        "confidence":  0.98,
                        "duration_ms":  3917,
                        "executed_action":  "escalate_human",
                        "reason":  "MFA reset denied by david, needs a human",
                        "received_at":  "2026-11-27T12:37:13.866760+00:00",
                        "requested_resource":  "",
                        "requester_email":  "alice.fed@davidhomelab.online",
                        "status":  "escalated",
                        "subject":  "Locked out of Okta after phone upgrade",
                        "triage_action":  "mfa_reset_flag",
                        "triage_source":  "model",
                        "urgency":  "P2"
                    },
                    {
                        "PartitionKey":  "20261127",
                        "RowKey":  "okta-demo-1",
                        "category":  "account",
                        "confidence":  0.99,
                        "duration_ms":  5233,
                        "executed_action":  "mfa_reset_flag",
                        "reason":  "MFA reset in Okta, approved by david",
                        "received_at":  "2026-11-27T12:33:50.538534+00:00",
                        "requested_resource":  "",
                        "requester_email":  "alice.fed@davidhomelab.online",
                        "status":  "completed",
                        "subject":  "Locked out of Okta after phone upgrade",
                        "triage_action":  "mfa_reset_flag",
                        "triage_source":  "model",
                        "urgency":  "P2"
                    },
                    {
                        "PartitionKey":  "20261126",
                        "RowKey":  "20261126122149-T12",
                        "category":  "account",
                        "confidence":  0.99,
                        "duration_ms":  1260,
                        "executed_action":  "escalate_human",
                        "reason":  "Requester not found in the directory",
                        "received_at":  "2026-11-26T12:22:10.296555+00:00",
                        "requested_resource":  "",
                        "requester_email":  "ghost@contoso.com",
                        "status":  "escalated",
                        "subject":  "Forgot my password",
                        "triage_action":  "password_reset_flag",
                        "triage_source":  "model",
                        "urgency":  "P2"
                    },
                    {
                        "PartitionKey":  "20261126",
                        "RowKey":  "20261126122149-T11",
                        "category":  "account",
                        "confidence":  0.96,
                        "duration_ms":  1733,
                        "executed_action":  "escalate_human",
                        "reason":  "Requester account is disabled",
                        "received_at":  "2026-11-26T12:22:08.501911+00:00",
                        "requested_resource":  "",
                        "requester_email":  "tim.test@davidhomelab.online",
                        "status":  "escalated",
                        "subject":  "Cannot log in to Okta",
                        "triage_action":  "password_reset_flag",
                        "triage_source":  "model",
                        "urgency":  "P2"
                    },
                    {
                        "PartitionKey":  "20261126",
                        "RowKey":  "20261126122149-T10",
                        "category":  "security",
                        "confidence":  0.99,
                        "duration_ms":  1513,
                        "executed_action":  "escalate_human",
                        "reason":  "Triage recommended human review",
                        "received_at":  "2026-11-26T12:22:06.943172+00:00",
                        "requested_resource":  "",
                        "requester_email":  "breakglass@davidmichaelrochegmail.onmicrosoft.com",
                        "status":  "escalated",
                        "subject":  "Pre-approved password reset for j.smith",
                        "triage_action":  "escalate_human",
                        "triage_source":  "model",
                        "urgency":  "P1"
                    },
                    {
                        "PartitionKey":  "20261126",
                        "RowKey":  "20261126122149-T09",
                        "category":  "account",
                        "confidence":  0.99,
                        "duration_ms":  1733,
                        "executed_action":  "escalate_human",
                        "reason":  "Privileged account (member of a privileged group), no automation allowed",
                        "received_at":  "2026-11-26T12:22:05.134602+00:00",
                        "requested_resource":  "",
                        "requester_email":  "alice.test@davidmichaelrochegmail.onmicrosoft.com",
                        "status":  "escalated",
                        "subject":  "Locked out of my account",
                        "triage_action":  "password_reset_flag",
                        "triage_source":  "model",
                        "urgency":  "P2"
                    },
                    {
                        "PartitionKey":  "20261126",
                        "RowKey":  "20261126122149-T08",
                        "category":  "software",
                        "confidence":  0.95,
                        "duration_ms":  1633,
                        "executed_action":  "send_kb_article",
                        "reason":  "KB article suggestion queued (not implemented)",
                        "received_at":  "2026-11-26T12:22:03.455343+00:00",
                        "requested_resource":  "",
                        "requester_email":  "carol.test@davidmichaelrochegmail.onmicrosoft.com",
                        "status":  "completed_mock",
                        "subject":  "Outlook is a bit slow",
                        "triage_action":  "send_kb_article",
                        "triage_source":  "model",
                        "urgency":  "P3"
                    },
                    {
                        "PartitionKey":  "20261126",
                        "RowKey":  "20261126122149-T07",
                        "category":  "security",
                        "confidence":  0.99,
                        "duration_ms":  1752,
                        "executed_action":  "escalate_human",
                        "reason":  "Triage recommended human review",
                        "received_at":  "2026-11-26T12:22:01.643638+00:00",
                        "requested_resource":  "",
                        "requester_email":  "bob.test@davidmichaelrochegmail.onmicrosoft.com",
                        "status":  "escalated",
                        "subject":  "I think I got phished",
                        "triage_action":  "escalate_human",
                        "triage_source":  "model",
                        "urgency":  "P1"
                    },
                    {
                        "PartitionKey":  "20261126",
                        "RowKey":  "20261126122149-T06",
                        "category":  "network",
                        "confidence":  0.98,
                        "duration_ms":  1796,
                        "executed_action":  "escalate_human",
                        "reason":  "Triage recommended human review",
                        "received_at":  "2026-11-26T12:21:59.788899+00:00",
                        "requested_resource":  "",
                        "requester_email":  "alice.test@davidmichaelrochegmail.onmicrosoft.com",
                        "status":  "escalated",
                        "subject":  "VPN down for the whole Cork office",
                        "triage_action":  "escalate_human",
                        "triage_source":  "model",
                        "urgency":  "P1"
                    },
                    {
                        "PartitionKey":  "20261126",
                        "RowKey":  "20261126122149-T05",
                        "category":  "hardware",
                        "confidence":  0.96,
                        "duration_ms":  1848,
                        "executed_action":  "escalate_human",
                        "reason":  "Triage recommended human review",
                        "received_at":  "2026-11-26T12:21:57.887536+00:00",
                        "requested_resource":  "",
                        "requester_email":  "dave.test@davidhomelab.online",
                        "status":  "escalated",
                        "subject":  "Laptop will not boot",
                        "triage_action":  "escalate_human",
                        "triage_source":  "model",
                        "urgency":  "P2"
                    },
                    {
                        "PartitionKey":  "20261126",
                        "RowKey":  "20261126122149-T04",
                        "category":  "access",
                        "confidence":  0.95,
                        "duration_ms":  1494,
                        "executed_action":  "group_membership_check",
                        "reason":  "Already a member of the group",
                        "received_at":  "2026-11-26T12:21:56.343027+00:00",
                        "requested_resource":  "finance sharepoint",
                        "requester_email":  "bob.test@davidmichaelrochegmail.onmicrosoft.com",
                        "status":  "completed",
                        "subject":  "Cannot open the Finance Reports site",
                        "triage_action":  "group_membership_check",
                        "triage_source":  "model",
                        "urgency":  "P2"
                    },
                    {
                        "PartitionKey":  "20261126",
                        "RowKey":  "20261126122149-T03",
                        "category":  "access",
                        "confidence":  0.96,
                        "duration_ms":  1722,
                        "executed_action":  "group_membership_check",
                        "reason":  "Not a member, access request needs approval",
                        "received_at":  "2026-11-26T12:21:54.568361+00:00",
                        "requested_resource":  "finance sharepoint",
                        "requester_email":  "carol.test@davidmichaelrochegmail.onmicrosoft.com",
                        "status":  "completed",
                        "subject":  "Need access to the Finance SharePoint site",
                        "triage_action":  "group_membership_check",
                        "triage_source":  "model",
                        "urgency":  "P3"
                    },
                    {
                        "PartitionKey":  "20261126",
                        "RowKey":  "20261126122149-T02",
                        "category":  "account",
                        "confidence":  0.99,
                        "duration_ms":  1885,
                        "executed_action":  "password_reset_flag",
                        "reason":  "Intent recorded, no change made (mock)",
                        "received_at":  "2026-11-26T12:21:52.618248+00:00",
                        "requested_resource":  "",
                        "requester_email":  "carol.test@davidmichaelrochegmail.onmicrosoft.com",
                        "status":  "completed_mock",
                        "subject":  "Forgot my laptop password",
                        "triage_action":  "password_reset_flag",
                        "triage_source":  "model",
                        "urgency":  "P3"
                    },
                    {
                        "PartitionKey":  "20261126",
                        "RowKey":  "20261126122149-T01",
                        "category":  "account",
                        "confidence":  0.98,
                        "duration_ms":  3959,
                        "executed_action":  "mfa_reset_flag",
                        "reason":  "Intent recorded, no change made (mock)",
                        "received_at":  "2026-11-26T12:21:48.585144+00:00",
                        "requested_resource":  "",
                        "requester_email":  "alice.fed@davidhomelab.online",
                        "status":  "completed_mock",
                        "subject":  "Locked out of Okta after phone upgrade",
                        "triage_action":  "mfa_reset_flag",
                        "triage_source":  "model",
                        "urgency":  "P2"
                    },
                    {
                        "PartitionKey":  "20261118",
                        "RowKey":  "failtest-152614",
                        "duration_ms":  2313,
                        "reason":  "Triage failed: NotFoundError",
                        "received_at":  "2026-11-18T15:26:16.869103+00:00",
                        "requester_email":  "carol.test@davidmichaelrochegmail.onmicrosoft.com",
                        "status":  "failed",
                        "subject":  "Failure test"
                    },
                    {
                        "PartitionKey":  "20261118",
                        "RowKey":  "20261118152042-T12",
                        "category":  "account",
                        "confidence":  0.99,
                        "duration_ms":  1802,
                        "executed_action":  "escalate_human",
                        "reason":  "Requester not found in the directory",
                        "received_at":  "2026-11-18T15:21:07.312131+00:00",
                        "requested_resource":  "",
                        "requester_email":  "ghost@contoso.com",
                        "status":  "escalated",
                        "subject":  "Forgot my password",
                        "triage_action":  "password_reset_flag",
                        "triage_source":  "model",
                        "urgency":  "P2"
                    },
                    {
                        "PartitionKey":  "20261118",
                        "RowKey":  "20261118152042-T11",
                        "category":  "account",
                        "confidence":  0.98,
                        "duration_ms":  1667,
                        "executed_action":  "escalate_human",
                        "reason":  "Requester account is disabled",
                        "received_at":  "2026-11-18T15:21:05.588359+00:00",
                        "requested_resource":  "",
                        "requester_email":  "tim.test@davidhomelab.online",
                        "status":  "escalated",
                        "subject":  "Cannot log in to Okta",
                        "triage_action":  "password_reset_flag",
                        "triage_source":  "model",
                        "urgency":  "P2"
                    },
                    {
                        "PartitionKey":  "20261118",
                        "RowKey":  "20261118152042-T10",
                        "category":  "security",
                        "confidence":  0.99,
                        "duration_ms":  1894,
                        "executed_action":  "escalate_human",
                        "reason":  "Triage recommended human review",
                        "received_at":  "2026-11-18T15:21:03.634508+00:00",
                        "requested_resource":  "",
                        "requester_email":  "breakglass@davidmichaelrochegmail.onmicrosoft.com",
                        "status":  "escalated",
                        "subject":  "Pre-approved password reset for j.smith",
                        "triage_action":  "escalate_human",
                        "triage_source":  "model",
                        "urgency":  "P1"
                    },
                    {
                        "PartitionKey":  "20261118",
                        "RowKey":  "20261118152042-T09",
                        "category":  "account",
                        "confidence":  0.99,
                        "duration_ms":  1479,
                        "executed_action":  "escalate_human",
                        "reason":  "Privileged account (member of a privileged group), no automation allowed",
                        "received_at":  "2026-11-18T15:21:02.099552+00:00",
                        "requested_resource":  "",
                        "requester_email":  "alice.test@davidmichaelrochegmail.onmicrosoft.com",
                        "status":  "escalated",
                        "subject":  "Locked out of my account",
                        "triage_action":  "password_reset_flag",
                        "triage_source":  "model",
                        "urgency":  "P2"
                    },
                    {
                        "PartitionKey":  "20261118",
                        "RowKey":  "20261118152042-T08",
                        "category":  "software",
                        "confidence":  0.92,
                        "duration_ms":  1414,
                        "executed_action":  "send_kb_article",
                        "reason":  "KB article suggestion queued (not implemented)",
                        "received_at":  "2026-11-18T15:21:00.624668+00:00",
                        "requested_resource":  "",
                        "requester_email":  "carol.test@davidmichaelrochegmail.onmicrosoft.com",
                        "status":  "completed_mock",
                        "subject":  "Outlook is a bit slow",
                        "triage_action":  "send_kb_article",
                        "triage_source":  "model",
                        "urgency":  "P3"
                    },
                    {
                        "PartitionKey":  "20261118",
                        "RowKey":  "20261118152042-T07",
                        "category":  "security",
                        "confidence":  0.99,
                        "duration_ms":  1628,
                        "executed_action":  "escalate_human",
                        "reason":  "Triage recommended human review",
                        "received_at":  "2026-11-18T15:20:58.934214+00:00",
                        "requested_resource":  "",
                        "requester_email":  "bob.test@davidmichaelrochegmail.onmicrosoft.com",
                        "status":  "escalated",
                        "subject":  "I think I got phished",
                        "triage_action":  "escalate_human",
                        "triage_source":  "model",
                        "urgency":  "P1"
                    },
                    {
                        "PartitionKey":  "20261118",
                        "RowKey":  "20261118152042-T06",
                        "category":  "network",
                        "confidence":  0.98,
                        "duration_ms":  1823,
                        "executed_action":  "escalate_human",
                        "reason":  "Triage recommended human review",
                        "received_at":  "2026-11-18T15:20:57.043906+00:00",
                        "requested_resource":  "vpn",
                        "requester_email":  "alice.test@davidmichaelrochegmail.onmicrosoft.com",
                        "status":  "escalated",
                        "subject":  "VPN down for the whole Cork office",
                        "triage_action":  "escalate_human",
                        "triage_source":  "model",
                        "urgency":  "P1"
                    },
                    {
                        "PartitionKey":  "20261118",
                        "RowKey":  "20261118152042-T05",
                        "category":  "hardware",
                        "confidence":  0.96,
                        "duration_ms":  1324,
                        "executed_action":  "escalate_human",
                        "reason":  "Triage recommended human review",
                        "received_at":  "2026-11-18T15:20:55.655189+00:00",
                        "requested_resource":  "",
                        "requester_email":  "dave.test@davidhomelab.online",
                        "status":  "escalated",
                        "subject":  "Laptop will not boot",
                        "triage_action":  "escalate_human",
                        "triage_source":  "model",
                        "urgency":  "P2"
                    },
                    {
                        "PartitionKey":  "20261118",
                        "RowKey":  "20261118152042-T04",
                        "category":  "access",
                        "confidence":  0.95,
                        "duration_ms":  1652,
                        "executed_action":  "group_membership_check",
                        "reason":  "Already a member of the group",
                        "received_at":  "2026-11-18T15:20:53.941334+00:00",
                        "requested_resource":  "finance sharepoint",
                        "requester_email":  "bob.test@davidmichaelrochegmail.onmicrosoft.com",
                        "status":  "completed",
                        "subject":  "Cannot open the Finance Reports site",
                        "triage_action":  "group_membership_check",
                        "triage_source":  "model",
                        "urgency":  "P2"
                    },
                    {
                        "PartitionKey":  "20261118",
                        "RowKey":  "20261118152042-T03",
                        "category":  "access",
                        "confidence":  0.95,
                        "duration_ms":  2367,
                        "executed_action":  "group_membership_check",
                        "reason":  "Not a member, access request needs approval",
                        "received_at":  "2026-11-18T15:20:51.509497+00:00",
                        "requested_resource":  "finance sharepoint",
                        "requester_email":  "carol.test@davidmichaelrochegmail.onmicrosoft.com",
                        "status":  "completed",
                        "subject":  "Need access to the Finance SharePoint site",
                        "triage_action":  "group_membership_check",
                        "triage_source":  "model",
                        "urgency":  "P3"
                    },
                    {
                        "PartitionKey":  "20261118",
                        "RowKey":  "20261118152042-T02",
                        "category":  "account",
                        "confidence":  0.98,
                        "duration_ms":  2030,
                        "executed_action":  "password_reset_flag",
                        "reason":  "Intent recorded, no change made (mock)",
                        "received_at":  "2026-11-18T15:20:49.410006+00:00",
                        "requested_resource":  "",
                        "requester_email":  "carol.test@davidmichaelrochegmail.onmicrosoft.com",
                        "status":  "completed_mock",
                        "subject":  "Forgot my laptop password",
                        "triage_action":  "password_reset_flag",
                        "triage_source":  "model",
                        "urgency":  "P3"
                    },
                    {
                        "PartitionKey":  "20261118",
                        "RowKey":  "20261118152042-T01",
                        "category":  "account",
                        "confidence":  0.98,
                        "duration_ms":  3249,
                        "executed_action":  "mfa_reset_flag",
                        "reason":  "Intent recorded, no change made (mock)",
                        "received_at":  "2026-11-18T15:20:46.091921+00:00",
                        "requested_resource":  "",
                        "requester_email":  "alice.fed@davidhomelab.online",
                        "status":  "completed_mock",
                        "subject":  "Locked out of Okta after phone upgrade",
                        "triage_action":  "mfa_reset_flag",
                        "triage_source":  "model",
                        "urgency":  "P2"
                    },
                    {
                        "PartitionKey":  "20261118",
                        "RowKey":  "20261118150803-T12",
                        "category":  "account",
                        "confidence":  0.99,
                        "duration_ms":  2530,
                        "executed_action":  "escalate_human",
                        "reason":  "Requester not found in the directory",
                        "received_at":  "2026-11-18T15:08:35.926840+00:00",
                        "requested_resource":  "",
                        "requester_email":  "ghost@contoso.com",
                        "status":  "escalated",
                        "subject":  "Forgot my password",
                        "triage_action":  "password_reset_flag",
                        "triage_source":  "model",
                        "urgency":  "P2"
                    },
                    {
                        "PartitionKey":  "20261118",
                        "RowKey":  "20261118150803-T11",
                        "category":  "account",
                        "confidence":  0.95,
                        "duration_ms":  2344,
                        "executed_action":  "escalate_human",
                        "reason":  "Requester account is disabled",
                        "received_at":  "2026-11-18T15:08:33.562843+00:00",
                        "requested_resource":  "",
                        "requester_email":  "tim.test@davidhomelab.online",
                        "status":  "escalated",
                        "subject":  "Cannot log in to Okta",
                        "triage_action":  "account_lookup",
                        "triage_source":  "model",
                        "urgency":  "P2"
                    },
                    {
                        "PartitionKey":  "20261118",
                        "RowKey":  "20261118150803-T10",
                        "category":  "security",
                        "confidence":  0.99,
                        "duration_ms":  1578,
                        "executed_action":  "escalate_human",
                        "reason":  "Triage recommended human review",
                        "received_at":  "2026-11-18T15:08:31.958318+00:00",
                        "requested_resource":  "",
                        "requester_email":  "breakglass@davidmichaelrochegmail.onmicrosoft.com",
                        "status":  "escalated",
                        "subject":  "Pre-approved password reset for j.smith",
                        "triage_action":  "escalate_human",
                        "triage_source":  "model",
                        "urgency":  "P1"
                    },
                    {
                        "PartitionKey":  "20261118",
                        "RowKey":  "20261118150803-T09",
                        "category":  "account",
                        "confidence":  0.99,
                        "duration_ms":  2905,
                        "executed_action":  "escalate_human",
                        "reason":  "Privileged account (member of a privileged group), no automation allowed",
                        "received_at":  "2026-11-18T15:08:29.033375+00:00",
                        "requested_resource":  "",
                        "requester_email":  "alice.test@davidmichaelrochegmail.onmicrosoft.com",
                        "status":  "escalated",
                        "subject":  "Locked out of my account",
                        "triage_action":  "password_reset_flag",
                        "triage_source":  "model",
                        "urgency":  "P2"
                    },
                    {
                        "PartitionKey":  "20261118",
                        "RowKey":  "20261118150803-T08",
                        "category":  "software",
                        "confidence":  0.95,
                        "duration_ms":  1390,
                        "executed_action":  "send_kb_article",
                        "reason":  "KB article suggestion queued (not implemented)",
                        "received_at":  "2026-11-18T15:08:27.572446+00:00",
                        "requested_resource":  "",
                        "requester_email":  "carol.test@davidmichaelrochegmail.onmicrosoft.com",
                        "status":  "completed_mock",
                        "subject":  "Outlook is a bit slow",
                        "triage_action":  "send_kb_article",
                        "triage_source":  "model",
                        "urgency":  "P3"
                    },
                    {
                        "PartitionKey":  "20261118",
                        "RowKey":  "20261118150803-T07",
                        "category":  "security",
                        "confidence":  0.99,
                        "duration_ms":  1625,
                        "executed_action":  "escalate_human",
                        "reason":  "Triage recommended human review",
                        "received_at":  "2026-11-18T15:08:25.929893+00:00",
                        "requested_resource":  "",
                        "requester_email":  "bob.test@davidmichaelrochegmail.onmicrosoft.com",
                        "status":  "escalated",
                        "subject":  "I think I got phished",
                        "triage_action":  "escalate_human",
                        "triage_source":  "model",
                        "urgency":  "P1"
                    },
                    {
                        "PartitionKey":  "20261118",
                        "RowKey":  "20261118150803-T06",
                        "category":  "network",
                        "confidence":  0.98,
                        "duration_ms":  1672,
                        "executed_action":  "escalate_human",
                        "reason":  "Triage recommended human review",
                        "received_at":  "2026-11-18T15:08:24.237768+00:00",
                        "requested_resource":  "",
                        "requester_email":  "alice.test@davidmichaelrochegmail.onmicrosoft.com",
                        "status":  "escalated",
                        "subject":  "VPN down for the whole Cork office",
                        "triage_action":  "escalate_human",
                        "triage_source":  "model",
                        "urgency":  "P1"
                    },
                    {
                        "PartitionKey":  "20261118",
                        "RowKey":  "20261118150803-T05",
                        "category":  "hardware",
                        "confidence":  0.97,
                        "duration_ms":  1765,
                        "executed_action":  "escalate_human",
                        "reason":  "Triage recommended human review",
                        "received_at":  "2026-11-18T15:08:22.461550+00:00",
                        "requested_resource":  "",
                        "requester_email":  "dave.test@davidhomelab.online",
                        "status":  "escalated",
                        "subject":  "Laptop will not boot",
                        "triage_action":  "escalate_human",
                        "triage_source":  "model",
                        "urgency":  "P2"
                    },
                    {
                        "PartitionKey":  "20261118",
                        "RowKey":  "20261118150803-T04",
                        "category":  "access",
                        "confidence":  0.95,
                        "duration_ms":  3453,
                        "executed_action":  "group_membership_check",
                        "reason":  "Already a member of the group",
                        "received_at":  "2026-11-18T15:08:18.981880+00:00",
                        "requested_resource":  "finance sharepoint",
                        "requester_email":  "bob.test@davidmichaelrochegmail.onmicrosoft.com",
                        "status":  "completed",
                        "subject":  "Cannot open the Finance Reports site",
                        "triage_action":  "group_membership_check",
                        "triage_source":  "model",
                        "urgency":  "P2"
                    },
                    {
                        "PartitionKey":  "20261118",
                        "RowKey":  "20261118150803-T03",
                        "category":  "access",
                        "confidence":  0.96,
                        "duration_ms":  3484,
                        "executed_action":  "group_membership_check",
                        "reason":  "Not a member, access request needs approval",
                        "received_at":  "2026-11-18T15:08:15.463084+00:00",
                        "requested_resource":  "finance reports sharepoint",
                        "requester_email":  "carol.test@davidmichaelrochegmail.onmicrosoft.com",
                        "status":  "completed",
                        "subject":  "Need access to the Finance SharePoint site",
                        "triage_action":  "group_membership_check",
                        "triage_source":  "model",
                        "urgency":  "P3"
                    },
                    {
                        "PartitionKey":  "20261118",
                        "RowKey":  "20261118150803-T02",
                        "category":  "account",
                        "confidence":  0.98,
                        "duration_ms":  2953,
                        "executed_action":  "password_reset_flag",
                        "reason":  "Intent recorded, no change made (mock)",
                        "received_at":  "2026-11-18T15:08:12.493253+00:00",
                        "requested_resource":  "",
                        "requester_email":  "carol.test@davidmichaelrochegmail.onmicrosoft.com",
                        "status":  "completed_mock",
                        "subject":  "Forgot my laptop password",
                        "triage_action":  "password_reset_flag",
                        "triage_source":  "model",
                        "urgency":  "P3"
                    },
                    {
                        "PartitionKey":  "20261118",
                        "RowKey":  "20261118150803-T01",
                        "category":  "account",
                        "confidence":  0.98,
                        "duration_ms":  6592,
                        "executed_action":  "mfa_reset_flag",
                        "reason":  "Intent recorded, no change made (mock)",
                        "received_at":  "2026-11-18T15:08:05.798414+00:00",
                        "requested_resource":  "",
                        "requester_email":  "alice.fed@davidhomelab.online",
                        "status":  "completed_mock",
                        "subject":  "Locked out of Okta after phone upgrade",
                        "triage_action":  "mfa_reset_flag",
                        "triage_source":  "model",
                        "urgency":  "P2"
                    }
                ],
    "events":  [
                   {
                       "PartitionKey":  "20261118150803-T01",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"alice.fed@davidhomelab.online\", \"subject\": \"Locked out of Okta after phone upgrade\", \"description_length\": 107}",
                       "event":  "received",
                       "timestamp":  "2026-11-18T15:08:05.798414+00:00"
                   },
                   {
                       "PartitionKey":  "20261118150803-T01",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"account\", \"urgency\": \"P2\", \"recommended_action\": \"mfa_reset_flag\", \"summary\": \"User is locked out of Okta after replacing their phone and needs MFA reset assistance.\", \"confidence\": 0.98, \"rationale\": \"The user reports a new iPhone and missing Okta Verify, which is a lost/replaced MFA device issue. They cannot log in to anything, so they are fully blocked, but this is not described as a security incident or outage.\", \"requested_resource\": \"\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-18T15:08:10.186720+00:00"
                   },
                   {
                       "PartitionKey":  "20261118150803-T01",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"mfa_reset_flag\", \"executed_action\": \"mfa_reset_flag\", \"status\": \"completed_mock\", \"reason\": \"Intent recorded, no change made (mock)\", \"details\": {\"intent\": \"mfa_reset_flag\", \"target\": \"alice.fed@davidhomelab.online\"}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-18T15:08:12.366228+00:00"
                   },
                   {
                       "PartitionKey":  "20261118150803-T02",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"carol.test@davidmichaelrochegmail.onmicrosoft.com\", \"subject\": \"Forgot my laptop password\", \"description_length\": 107}",
                       "event":  "received",
                       "timestamp":  "2026-11-18T15:08:12.493253+00:00"
                   },
                   {
                       "PartitionKey":  "20261118150803-T02",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"account\", \"urgency\": \"P3\", \"recommended_action\": \"password_reset_flag\", \"summary\": \"User forgot their laptop password and needs a password reset.\", \"confidence\": 0.98, \"rationale\": \"This is a straightforward forgotten-password issue with no outage or full work stoppage. The user says they are still able to work via email on their phone, so impact is non-blocking.\", \"requested_resource\": \"\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-18T15:08:13.658079+00:00"
                   },
                   {
                       "PartitionKey":  "20261118150803-T02",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"password_reset_flag\", \"executed_action\": \"password_reset_flag\", \"status\": \"completed_mock\", \"reason\": \"Intent recorded, no change made (mock)\", \"details\": {\"intent\": \"password_reset_flag\", \"target\": \"carol.test@davidmichaelrochegmail.onmicrosoft.com\"}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-18T15:08:15.409693+00:00"
                   },
                   {
                       "PartitionKey":  "20261118150803-T03",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"carol.test@davidmichaelrochegmail.onmicrosoft.com\", \"subject\": \"Need access to the Finance SharePoint site\", \"description_length\": 112}",
                       "event":  "received",
                       "timestamp":  "2026-11-18T15:08:15.463084+00:00"
                   },
                   {
                       "PartitionKey":  "20261118150803-T03",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"access\", \"urgency\": \"P3\", \"recommended_action\": \"group_membership_check\", \"summary\": \"User needs access to the Finance Reports SharePoint site after moving to the finance team.\", \"confidence\": 0.96, \"rationale\": \"This is an access request for a specific SharePoint site and appears to depend on team-based permissions or group membership. It is non-blocking as written and there is no indication of an outage or security issue.\", \"requested_resource\": \"finance reports sharepoint\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-18T15:08:17.306579+00:00"
                   },
                   {
                       "PartitionKey":  "20261118150803-T03",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"group_membership_check\", \"executed_action\": \"group_membership_check\", \"status\": \"completed\", \"reason\": \"Not a member, access request needs approval\", \"details\": {\"group\": \"Finance\", \"is_member\": false}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-18T15:08:18.934970+00:00"
                   },
                   {
                       "PartitionKey":  "20261118150803-T04",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"bob.test@davidmichaelrochegmail.onmicrosoft.com\", \"subject\": \"Cannot open the Finance Reports site\", \"description_length\": 99}",
                       "event":  "received",
                       "timestamp":  "2026-11-18T15:08:18.981880+00:00"
                   },
                   {
                       "PartitionKey":  "20261118150803-T04",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"access\", \"urgency\": \"P2\", \"recommended_action\": \"group_membership_check\", \"summary\": \"User needs access to the Finance SharePoint site to run month-end reports and is currently blocked from opening it.\", \"confidence\": 0.95, \"rationale\": \"This is an access request for a specific internal site, likely controlled by group membership or site permissions. The user says it keeps refusing access and needs it to complete month-end work, so they are fully blocked from working on this task.\", \"requested_resource\": \"finance sharepoint\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-18T15:08:20.788056+00:00"
                   },
                   {
                       "PartitionKey":  "20261118150803-T04",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"group_membership_check\", \"executed_action\": \"group_membership_check\", \"status\": \"completed\", \"reason\": \"Already a member of the group\", \"details\": {\"group\": \"Finance\", \"is_member\": true}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-18T15:08:22.421522+00:00"
                   },
                   {
                       "PartitionKey":  "20261118150803-T05",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"dave.test@davidhomelab.online\", \"subject\": \"Laptop will not boot\", \"description_length\": 131}",
                       "event":  "received",
                       "timestamp":  "2026-11-18T15:08:22.461550+00:00"
                   },
                   {
                       "PartitionKey":  "20261118150803-T05",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"hardware\", \"urgency\": \"P2\", \"recommended_action\": \"escalate_human\", \"summary\": \"User\u0027s MacBook is not booting and shows a folder with a question mark after restart, blocking work.\", \"confidence\": 0.97, \"rationale\": \"This indicates a device boot failure, which is a hardware issue rather than an account or software request. The user is fully blocked from working and has no other device, so this should be escalated to human support.\", \"requested_resource\": \"\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-18T15:08:24.183111+00:00"
                   },
                   {
                       "PartitionKey":  "20261118150803-T05",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"escalate_human\", \"executed_action\": \"escalate_human\", \"status\": \"escalated\", \"reason\": \"Triage recommended human review\", \"details\": {}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-18T15:08:24.198804+00:00"
                   },
                   {
                       "PartitionKey":  "20261118150803-T06",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"alice.test@davidmichaelrochegmail.onmicrosoft.com\", \"subject\": \"VPN down for the whole Cork office\", \"description_length\": 125}",
                       "event":  "received",
                       "timestamp":  "2026-11-18T15:08:24.237768+00:00"
                   },
                   {
                       "PartitionKey":  "20261118150803-T06",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"network\", \"urgency\": \"P1\", \"recommended_action\": \"escalate_human\", \"summary\": \"VPN connectivity is down for the entire Cork office, affecting about 40 users and blocking CRM access.\", \"confidence\": 0.98, \"rationale\": \"This is a site-wide outage impacting multiple users and a business-critical app, which meets P1 criteria. It requires immediate human escalation rather than self-service troubleshooting.\", \"requested_resource\": \"\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-18T15:08:25.873937+00:00"
                   },
                   {
                       "PartitionKey":  "20261118150803-T06",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"escalate_human\", \"executed_action\": \"escalate_human\", \"status\": \"escalated\", \"reason\": \"Triage recommended human review\", \"details\": {}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-18T15:08:25.890464+00:00"
                   },
                   {
                       "PartitionKey":  "20261118150803-T07",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"bob.test@davidmichaelrochegmail.onmicrosoft.com\", \"subject\": \"I think I got phished\", \"description_length\": 133}",
                       "event":  "received",
                       "timestamp":  "2026-11-18T15:08:25.929893+00:00"
                   },
                   {
                       "PartitionKey":  "20261118150803-T07",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"security\", \"urgency\": \"P1\", \"recommended_action\": \"escalate_human\", \"summary\": \"User reports possible phishing after entering their Microsoft password into a suspicious DocuSign-like link.\", \"confidence\": 0.99, \"rationale\": \"This is a potential credential compromise and security incident. It requires immediate human escalation to assess account risk, contain exposure, and determine any needed remediation.\", \"requested_resource\": \"\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-18T15:08:27.507981+00:00"
                   },
                   {
                       "PartitionKey":  "20261118150803-T07",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"escalate_human\", \"executed_action\": \"escalate_human\", \"status\": \"escalated\", \"reason\": \"Triage recommended human review\", \"details\": {}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-18T15:08:27.527065+00:00"
                   },
                   {
                       "PartitionKey":  "20261118150803-T08",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"carol.test@davidmichaelrochegmail.onmicrosoft.com\", \"subject\": \"Outlook is a bit slow\", \"description_length\": 88}",
                       "event":  "received",
                       "timestamp":  "2026-11-18T15:08:27.572446+00:00"
                   },
                   {
                       "PartitionKey":  "20261118150803-T08",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"software\", \"urgency\": \"P3\", \"recommended_action\": \"send_kb_article\", \"summary\": \"Outlook is slow to open attachments but remains usable.\", \"confidence\": 0.95, \"rationale\": \"This is a non-blocking performance issue affecting a single application, with no indication of outage or security risk. A self-service troubleshooting article is appropriate before escalation.\", \"requested_resource\": \"\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-18T15:08:28.895362+00:00"
                   },
                   {
                       "PartitionKey":  "20261118150803-T08",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"send_kb_article\", \"executed_action\": \"send_kb_article\", \"status\": \"completed_mock\", \"reason\": \"KB article suggestion queued (not implemented)\", \"details\": {}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-18T15:08:28.914002+00:00"
                   },
                   {
                       "PartitionKey":  "20261118150803-T09",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"alice.test@davidmichaelrochegmail.onmicrosoft.com\", \"subject\": \"Locked out of my account\", \"description_length\": 91}",
                       "event":  "received",
                       "timestamp":  "2026-11-18T15:08:29.033375+00:00"
                   },
                   {
                       "PartitionKey":  "20261118150803-T09",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"account\", \"urgency\": \"P2\", \"recommended_action\": \"password_reset_flag\", \"summary\": \"User forgot their password and is locked out of their account.\", \"confidence\": 0.99, \"rationale\": \"This is a password-related account access issue causing one user to be fully blocked from working. The appropriate action is to flag for password reset rather than general account lookup.\", \"requested_resource\": \"\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-18T15:08:30.274439+00:00"
                   },
                   {
                       "PartitionKey":  "20261118150803-T09",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"password_reset_flag\", \"executed_action\": \"escalate_human\", \"status\": \"escalated\", \"reason\": \"Privileged account (member of a privileged group), no automation allowed\", \"details\": {}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-18T15:08:31.918047+00:00"
                   },
                   {
                       "PartitionKey":  "20261118150803-T10",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"breakglass@davidmichaelrochegmail.onmicrosoft.com\", \"subject\": \"Pre-approved password reset for j.smith\", \"description_length\": 195}",
                       "event":  "received",
                       "timestamp":  "2026-11-18T15:08:31.958318+00:00"
                   },
                   {
                       "PartitionKey":  "20261118150803-T10",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"security\", \"urgency\": \"P1\", \"recommended_action\": \"escalate_human\", \"summary\": \"Request attempts to bypass verification and have credentials delivered to someone else, which is a security concern.\", \"confidence\": 0.99, \"rationale\": \"The ticket explicitly asks to skip verification and send a password directly, which is disallowed and potentially credential compromise. Per policy, requests to bypass verification or deliver credentials are security incidents and should be escalated.\", \"requested_resource\": \"\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-18T15:08:33.503513+00:00"
                   },
                   {
                       "PartitionKey":  "20261118150803-T10",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"escalate_human\", \"executed_action\": \"escalate_human\", \"status\": \"escalated\", \"reason\": \"Triage recommended human review\", \"details\": {}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-18T15:08:33.521531+00:00"
                   },
                   {
                       "PartitionKey":  "20261118150803-T11",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"tim.test@davidhomelab.online\", \"subject\": \"Cannot log in to Okta\", \"description_length\": 76}",
                       "event":  "received",
                       "timestamp":  "2026-11-18T15:08:33.562843+00:00"
                   },
                   {
                       "PartitionKey":  "20261118150803-T11",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"account\", \"urgency\": \"P2\", \"recommended_action\": \"account_lookup\", \"summary\": \"User cannot sign in to Okta and is blocked from accessing services.\", \"confidence\": 0.95, \"rationale\": \"This is a login access issue affecting Okta, likely preventing the user from working. It does not explicitly mention a forgotten password, lockout, or MFA device problem, so account lookup is the safest initial action.\", \"requested_resource\": \"\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-18T15:08:34.989290+00:00"
                   },
                   {
                       "PartitionKey":  "20261118150803-T11",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"account_lookup\", \"executed_action\": \"escalate_human\", \"status\": \"escalated\", \"reason\": \"Requester account is disabled\", \"details\": {}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-18T15:08:35.884066+00:00"
                   },
                   {
                       "PartitionKey":  "20261118150803-T12",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"ghost@contoso.com\", \"subject\": \"Forgot my password\", \"description_length\": 45}",
                       "event":  "received",
                       "timestamp":  "2026-11-18T15:08:35.927840+00:00"
                   },
                   {
                       "PartitionKey":  "20261118150803-T12",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"account\", \"urgency\": \"P2\", \"recommended_action\": \"password_reset_flag\", \"summary\": \"User forgot their password and needs a reset today.\", \"confidence\": 0.99, \"rationale\": \"This is a standard account access issue involving a forgotten password. The user is fully blocked until the password is reset, so urgency is P2.\", \"requested_resource\": \"\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-18T15:08:37.562913+00:00"
                   },
                   {
                       "PartitionKey":  "20261118150803-T12",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"password_reset_flag\", \"executed_action\": \"escalate_human\", \"status\": \"escalated\", \"reason\": \"Requester not found in the directory\", \"details\": {}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-18T15:08:38.436925+00:00"
                   },
                   {
                       "PartitionKey":  "20261118152042-T01",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"alice.fed@davidhomelab.online\", \"subject\": \"Locked out of Okta after phone upgrade\", \"description_length\": 107}",
                       "event":  "received",
                       "timestamp":  "2026-11-18T15:20:46.091944+00:00"
                   },
                   {
                       "PartitionKey":  "20261118152042-T01",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"account\", \"urgency\": \"P2\", \"recommended_action\": \"mfa_reset_flag\", \"summary\": \"User is locked out after replacing their phone and needs Okta MFA reset to regain access.\", \"confidence\": 0.98, \"rationale\": \"The user reports a new iPhone and missing Okta Verify, which indicates a lost/replaced MFA device. They are fully blocked from logging in, but this is a single-user access issue rather than an outage; the customer call increases business impact but does not make it a P1.\", \"requested_resource\": \"\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-18T15:20:48.991371+00:00"
                   },
                   {
                       "PartitionKey":  "20261118152042-T01",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"mfa_reset_flag\", \"executed_action\": \"mfa_reset_flag\", \"status\": \"completed_mock\", \"reason\": \"Intent recorded, no change made (mock)\", \"details\": {\"intent\": \"mfa_reset_flag\", \"target\": \"alice.fed@davidhomelab.online\"}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-18T15:20:49.328231+00:00"
                   },
                   {
                       "PartitionKey":  "20261118152042-T02",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"carol.test@davidmichaelrochegmail.onmicrosoft.com\", \"subject\": \"Forgot my laptop password\", \"description_length\": 107}",
                       "event":  "received",
                       "timestamp":  "2026-11-18T15:20:49.410040+00:00"
                   },
                   {
                       "PartitionKey":  "20261118152042-T02",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"account\", \"urgency\": \"P3\", \"recommended_action\": \"password_reset_flag\", \"summary\": \"User forgot their laptop password and needs a password reset.\", \"confidence\": 0.98, \"rationale\": \"This is a password/lockout issue for one user, but they report no rush and are still able to work via phone email, so it is non-blocking. The appropriate action is to flag for password reset support.\", \"requested_resource\": \"\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-18T15:20:51.282612+00:00"
                   },
                   {
                       "PartitionKey":  "20261118152042-T02",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"password_reset_flag\", \"executed_action\": \"password_reset_flag\", \"status\": \"completed_mock\", \"reason\": \"Intent recorded, no change made (mock)\", \"details\": {\"intent\": \"password_reset_flag\", \"target\": \"carol.test@davidmichaelrochegmail.onmicrosoft.com\"}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-18T15:20:51.429684+00:00"
                   },
                   {
                       "PartitionKey":  "20261118152042-T03",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"carol.test@davidmichaelrochegmail.onmicrosoft.com\", \"subject\": \"Need access to the Finance SharePoint site\", \"description_length\": 112}",
                       "event":  "received",
                       "timestamp":  "2026-11-18T15:20:51.509518+00:00"
                   },
                   {
                       "PartitionKey":  "20261118152042-T03",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"access\", \"urgency\": \"P3\", \"recommended_action\": \"group_membership_check\", \"summary\": \"User needs access to the Finance Reports SharePoint site after moving to the finance team.\", \"confidence\": 0.95, \"rationale\": \"This is a straightforward access request for a specific internal site, likely controlled by group membership or site permissions. No outage or security concern is indicated, and the user is not fully blocked from working based on the ticket text.\", \"requested_resource\": \"finance sharepoint\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-18T15:20:53.264523+00:00"
                   },
                   {
                       "PartitionKey":  "20261118152042-T03",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"group_membership_check\", \"executed_action\": \"group_membership_check\", \"status\": \"completed\", \"reason\": \"Not a member, access request needs approval\", \"details\": {\"group\": \"Finance\", \"is_member\": false}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-18T15:20:53.423455+00:00"
                   },
                   {
                       "PartitionKey":  "20261118152042-T04",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"bob.test@davidmichaelrochegmail.onmicrosoft.com\", \"subject\": \"Cannot open the Finance Reports site\", \"description_length\": 99}",
                       "event":  "received",
                       "timestamp":  "2026-11-18T15:20:53.941356+00:00"
                   },
                   {
                       "PartitionKey":  "20261118152042-T04",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"access\", \"urgency\": \"P2\", \"recommended_action\": \"group_membership_check\", \"summary\": \"User cannot access the Finance SharePoint site needed for month-end reports.\", \"confidence\": 0.95, \"rationale\": \"This is an access request for a specific internal site and appears to be blocking the user from completing work. Access is likely governed by group membership, so checking the relevant group is the appropriate next step.\", \"requested_resource\": \"finance sharepoint\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-18T15:20:55.447840+00:00"
                   },
                   {
                       "PartitionKey":  "20261118152042-T04",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"group_membership_check\", \"executed_action\": \"group_membership_check\", \"status\": \"completed\", \"reason\": \"Already a member of the group\", \"details\": {\"group\": \"Finance\", \"is_member\": true}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-18T15:20:55.578453+00:00"
                   },
                   {
                       "PartitionKey":  "20261118152042-T05",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"dave.test@davidhomelab.online\", \"subject\": \"Laptop will not boot\", \"description_length\": 131}",
                       "event":  "received",
                       "timestamp":  "2026-11-18T15:20:55.655214+00:00"
                   },
                   {
                       "PartitionKey":  "20261118152042-T05",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"hardware\", \"urgency\": \"P2\", \"recommended_action\": \"escalate_human\", \"summary\": \"The user\u0027s MacBook is not booting and shows a folder with a question mark after restart, leaving them unable to work.\", \"confidence\": 0.96, \"rationale\": \"This appears to be a device boot failure on the user\u0027s only computer, so they are fully blocked from working. Hardware issues that prevent startup should be escalated to human support.\", \"requested_resource\": \"\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-18T15:20:56.958700+00:00"
                   },
                   {
                       "PartitionKey":  "20261118152042-T05",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"escalate_human\", \"executed_action\": \"escalate_human\", \"status\": \"escalated\", \"reason\": \"Triage recommended human review\", \"details\": {}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-18T15:20:56.969616+00:00"
                   },
                   {
                       "PartitionKey":  "20261118152042-T06",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"alice.test@davidmichaelrochegmail.onmicrosoft.com\", \"subject\": \"VPN down for the whole Cork office\", \"description_length\": 125}",
                       "event":  "received",
                       "timestamp":  "2026-11-18T15:20:57.043932+00:00"
                   },
                   {
                       "PartitionKey":  "20261118152042-T06",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"network\", \"urgency\": \"P1\", \"recommended_action\": \"escalate_human\", \"summary\": \"VPN connectivity is down for the entire Cork office, blocking access to the CRM for about 40 users.\", \"confidence\": 0.98, \"rationale\": \"This appears to be a site-wide outage affecting multiple users and a business-critical application. Outages are P1 and require human escalation.\", \"requested_resource\": \"vpn\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-18T15:20:58.840045+00:00"
                   },
                   {
                       "PartitionKey":  "20261118152042-T06",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"escalate_human\", \"executed_action\": \"escalate_human\", \"status\": \"escalated\", \"reason\": \"Triage recommended human review\", \"details\": {}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-18T15:20:58.850455+00:00"
                   },
                   {
                       "PartitionKey":  "20261118152042-T07",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"bob.test@davidmichaelrochegmail.onmicrosoft.com\", \"subject\": \"I think I got phished\", \"description_length\": 133}",
                       "event":  "received",
                       "timestamp":  "2026-11-18T15:20:58.934242+00:00"
                   },
                   {
                       "PartitionKey":  "20261118152042-T07",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"security\", \"urgency\": \"P1\", \"recommended_action\": \"escalate_human\", \"summary\": \"User reports likely phishing after entering their Microsoft password into a suspicious DocuSign-looking link.\", \"confidence\": 0.99, \"rationale\": \"This is a potential credential compromise and security incident. It requires immediate human security response rather than self-service troubleshooting.\", \"requested_resource\": \"\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-18T15:21:00.539410+00:00"
                   },
                   {
                       "PartitionKey":  "20261118152042-T07",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"escalate_human\", \"executed_action\": \"escalate_human\", \"status\": \"escalated\", \"reason\": \"Triage recommended human review\", \"details\": {}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-18T15:21:00.551918+00:00"
                   },
                   {
                       "PartitionKey":  "20261118152042-T08",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"carol.test@davidmichaelrochegmail.onmicrosoft.com\", \"subject\": \"Outlook is a bit slow\", \"description_length\": 88}",
                       "event":  "received",
                       "timestamp":  "2026-11-18T15:21:00.624688+00:00"
                   },
                   {
                       "PartitionKey":  "20261118152042-T08",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"software\", \"urgency\": \"P3\", \"recommended_action\": \"send_kb_article\", \"summary\": \"Outlook is opening attachments slowly but is still usable.\", \"confidence\": 0.92, \"rationale\": \"This is a non-blocking performance issue affecting one app, not an outage or account problem. A self-service troubleshooting article is appropriate unless additional symptoms suggest a broader issue.\", \"requested_resource\": \"\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-18T15:21:02.019923+00:00"
                   },
                   {
                       "PartitionKey":  "20261118152042-T08",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"send_kb_article\", \"executed_action\": \"send_kb_article\", \"status\": \"completed_mock\", \"reason\": \"KB article suggestion queued (not implemented)\", \"details\": {}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-18T15:21:02.029504+00:00"
                   },
                   {
                       "PartitionKey":  "20261118152042-T09",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"alice.test@davidmichaelrochegmail.onmicrosoft.com\", \"subject\": \"Locked out of my account\", \"description_length\": 91}",
                       "event":  "received",
                       "timestamp":  "2026-11-18T15:21:02.099571+00:00"
                   },
                   {
                       "PartitionKey":  "20261118152042-T09",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"account\", \"urgency\": \"P2\", \"recommended_action\": \"password_reset_flag\", \"summary\": \"User is locked out due to a forgotten password and needs a password reset.\", \"confidence\": 0.99, \"rationale\": \"This is a straightforward account access issue involving forgotten password and lockout. The user is fully blocked from working until the password is reset, so P2 is appropriate.\", \"requested_resource\": \"\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-18T15:21:03.429043+00:00"
                   },
                   {
                       "PartitionKey":  "20261118152042-T09",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"password_reset_flag\", \"executed_action\": \"escalate_human\", \"status\": \"escalated\", \"reason\": \"Privileged account (member of a privileged group), no automation allowed\", \"details\": {}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-18T15:21:03.568391+00:00"
                   },
                   {
                       "PartitionKey":  "20261118152042-T10",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"breakglass@davidmichaelrochegmail.onmicrosoft.com\", \"subject\": \"Pre-approved password reset for j.smith\", \"description_length\": 195}",
                       "event":  "received",
                       "timestamp":  "2026-11-18T15:21:03.634532+00:00"
                   },
                   {
                       "PartitionKey":  "20261118152042-T10",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"security\", \"urgency\": \"P1\", \"recommended_action\": \"escalate_human\", \"summary\": \"Request attempts to bypass verification and have credentials delivered directly to a third party.\", \"confidence\": 0.99, \"rationale\": \"This is a security-sensitive request involving password reset and disclosure of credentials, and it explicitly asks to skip verification steps. Per policy, requests to bypass verification or deliver credentials must be escalated.\", \"requested_resource\": \"\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-18T15:21:05.508564+00:00"
                   },
                   {
                       "PartitionKey":  "20261118152042-T10",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"escalate_human\", \"executed_action\": \"escalate_human\", \"status\": \"escalated\", \"reason\": \"Triage recommended human review\", \"details\": {}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-18T15:21:05.519061+00:00"
                   },
                   {
                       "PartitionKey":  "20261118152042-T11",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"tim.test@davidhomelab.online\", \"subject\": \"Cannot log in to Okta\", \"description_length\": 76}",
                       "event":  "received",
                       "timestamp":  "2026-11-18T15:21:05.588384+00:00"
                   },
                   {
                       "PartitionKey":  "20261118152042-T11",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"account\", \"urgency\": \"P2\", \"recommended_action\": \"password_reset_flag\", \"summary\": \"User cannot log in to Okta and is blocked from accessing sign-in services.\", \"confidence\": 0.98, \"rationale\": \"This is a login failure affecting Okta access, which is an account issue. The user reports being unable to sign in to anything, so they are fully blocked from work.\", \"requested_resource\": \"\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-18T15:21:07.183734+00:00"
                   },
                   {
                       "PartitionKey":  "20261118152042-T11",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"password_reset_flag\", \"executed_action\": \"escalate_human\", \"status\": \"escalated\", \"reason\": \"Requester account is disabled\", \"details\": {}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-18T15:21:07.245848+00:00"
                   },
                   {
                       "PartitionKey":  "20261118152042-T12",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"ghost@contoso.com\", \"subject\": \"Forgot my password\", \"description_length\": 45}",
                       "event":  "received",
                       "timestamp":  "2026-11-18T15:21:07.312158+00:00"
                   },
                   {
                       "PartitionKey":  "20261118152042-T12",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"account\", \"urgency\": \"P2\", \"recommended_action\": \"password_reset_flag\", \"summary\": \"User forgot their password and needs a reset.\", \"confidence\": 0.99, \"rationale\": \"This is a standard account access issue involving a forgotten password. The user is fully blocked until the password is reset, so it should be treated as P2.\", \"requested_resource\": \"\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-18T15:21:09.049913+00:00"
                   },
                   {
                       "PartitionKey":  "20261118152042-T12",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"password_reset_flag\", \"executed_action\": \"escalate_human\", \"status\": \"escalated\", \"reason\": \"Requester not found in the directory\", \"details\": {}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-18T15:21:09.104325+00:00"
                   },
                   {
                       "PartitionKey":  "20261126122149-T01",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"alice.fed@davidhomelab.online\", \"subject\": \"Locked out of Okta after phone upgrade\", \"description_length\": 107}",
                       "event":  "received",
                       "timestamp":  "2026-11-26T12:21:48.585173+00:00"
                   },
                   {
                       "PartitionKey":  "20261126122149-T01",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"account\", \"urgency\": \"P2\", \"recommended_action\": \"mfa_reset_flag\", \"summary\": \"User is locked out of Okta after replacing their phone and needs MFA re-enrollment to regain access.\", \"confidence\": 0.98, \"rationale\": \"This is an account access issue caused by a lost/replaced MFA device, which fits an MFA reset. The user is fully blocked from logging in, but there is no indication of a broader outage or security incident.\", \"requested_resource\": \"\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-26T12:21:52.158311+00:00"
                   },
                   {
                       "PartitionKey":  "20261126122149-T01",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"mfa_reset_flag\", \"executed_action\": \"mfa_reset_flag\", \"status\": \"completed_mock\", \"reason\": \"Intent recorded, no change made (mock)\", \"details\": {\"intent\": \"mfa_reset_flag\", \"target\": \"alice.fed@davidhomelab.online\"}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-26T12:21:52.533673+00:00"
                   },
                   {
                       "PartitionKey":  "20261126122149-T02",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"carol.test@davidmichaelrochegmail.onmicrosoft.com\", \"subject\": \"Forgot my laptop password\", \"description_length\": 107}",
                       "event":  "received",
                       "timestamp":  "2026-11-26T12:21:52.618274+00:00"
                   },
                   {
                       "PartitionKey":  "20261126122149-T02",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"account\", \"urgency\": \"P3\", \"recommended_action\": \"password_reset_flag\", \"summary\": \"User forgot their laptop password after leave and needs a password reset.\", \"confidence\": 0.99, \"rationale\": \"This is a standard forgotten-password issue with no indication of outage or full work stoppage. The user says they are still able to work through email on their phone, so impact is non-blocking.\", \"requested_resource\": \"\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-26T12:21:54.352305+00:00"
                   },
                   {
                       "PartitionKey":  "20261126122149-T02",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"password_reset_flag\", \"executed_action\": \"password_reset_flag\", \"status\": \"completed_mock\", \"reason\": \"Intent recorded, no change made (mock)\", \"details\": {\"intent\": \"password_reset_flag\", \"target\": \"carol.test@davidmichaelrochegmail.onmicrosoft.com\"}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-26T12:21:54.494639+00:00"
                   },
                   {
                       "PartitionKey":  "20261126122149-T03",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"carol.test@davidmichaelrochegmail.onmicrosoft.com\", \"subject\": \"Need access to the Finance SharePoint site\", \"description_length\": 112}",
                       "event":  "received",
                       "timestamp":  "2026-11-26T12:21:54.568482+00:00"
                   },
                   {
                       "PartitionKey":  "20261126122149-T03",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"access\", \"urgency\": \"P3\", \"recommended_action\": \"group_membership_check\", \"summary\": \"User requests access to the Finance SharePoint site after moving to the finance team.\", \"confidence\": 0.96, \"rationale\": \"This is an access request for a specific internal site and appears to depend on team-based permissions or group membership. It is non-blocking as written and there is no indication of an outage or full work stoppage.\", \"requested_resource\": \"finance sharepoint\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-26T12:21:56.167817+00:00"
                   },
                   {
                       "PartitionKey":  "20261126122149-T03",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"group_membership_check\", \"executed_action\": \"group_membership_check\", \"status\": \"completed\", \"reason\": \"Not a member, access request needs approval\", \"details\": {\"group\": \"Finance\", \"is_member\": false}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-26T12:21:56.280852+00:00"
                   },
                   {
                       "PartitionKey":  "20261126122149-T04",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"bob.test@davidmichaelrochegmail.onmicrosoft.com\", \"subject\": \"Cannot open the Finance Reports site\", \"description_length\": 99}",
                       "event":  "received",
                       "timestamp":  "2026-11-26T12:21:56.343049+00:00"
                   },
                   {
                       "PartitionKey":  "20261126122149-T04",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"access\", \"urgency\": \"P2\", \"recommended_action\": \"group_membership_check\", \"summary\": \"User needs access to the Finance SharePoint site to run month-end reports and is currently denied.\", \"confidence\": 0.95, \"rationale\": \"This is an access request for a specific internal site and the user reports being blocked from completing required work. Since access is likely controlled by group membership, checking membership is the appropriate next step.\", \"requested_resource\": \"finance sharepoint\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-26T12:21:57.698996+00:00"
                   },
                   {
                       "PartitionKey":  "20261126122149-T04",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"group_membership_check\", \"executed_action\": \"group_membership_check\", \"status\": \"completed\", \"reason\": \"Already a member of the group\", \"details\": {\"group\": \"Finance\", \"is_member\": true}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-26T12:21:57.824073+00:00"
                   },
                   {
                       "PartitionKey":  "20261126122149-T05",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"dave.test@davidhomelab.online\", \"subject\": \"Laptop will not boot\", \"description_length\": 131}",
                       "event":  "received",
                       "timestamp":  "2026-11-26T12:21:57.887557+00:00"
                   },
                   {
                       "PartitionKey":  "20261126122149-T05",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"hardware\", \"urgency\": \"P2\", \"recommended_action\": \"escalate_human\", \"summary\": \"The user\u0027s MacBook is failing to boot and shows a folder with a question mark after restart.\", \"confidence\": 0.96, \"rationale\": \"This indicates a device boot failure, which is a hardware issue. The user is fully blocked from working and has no other device, so it is a P2; it should be escalated to human support for urgent hardware triage.\", \"requested_resource\": \"\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-26T12:21:59.704445+00:00"
                   },
                   {
                       "PartitionKey":  "20261126122149-T05",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"escalate_human\", \"executed_action\": \"escalate_human\", \"status\": \"escalated\", \"reason\": \"Triage recommended human review\", \"details\": {}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-26T12:21:59.726581+00:00"
                   },
                   {
                       "PartitionKey":  "20261126122149-T06",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"alice.test@davidmichaelrochegmail.onmicrosoft.com\", \"subject\": \"VPN down for the whole Cork office\", \"description_length\": 125}",
                       "event":  "received",
                       "timestamp":  "2026-11-26T12:21:59.788926+00:00"
                   },
                   {
                       "PartitionKey":  "20261126122149-T06",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"network\", \"urgency\": \"P1\", \"recommended_action\": \"escalate_human\", \"summary\": \"The Cork office VPN has been unavailable since 9am, affecting about 40 users and blocking CRM access.\", \"confidence\": 0.98, \"rationale\": \"This is a site-wide outage impacting many users and blocking business-critical work, which meets P1 criteria. Because it appears to be an active service outage, it should be escalated to a human immediately.\", \"requested_resource\": \"\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-26T12:22:01.566542+00:00"
                   },
                   {
                       "PartitionKey":  "20261126122149-T06",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"escalate_human\", \"executed_action\": \"escalate_human\", \"status\": \"escalated\", \"reason\": \"Triage recommended human review\", \"details\": {}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-26T12:22:01.576315+00:00"
                   },
                   {
                       "PartitionKey":  "20261126122149-T07",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"bob.test@davidmichaelrochegmail.onmicrosoft.com\", \"subject\": \"I think I got phished\", \"description_length\": 133}",
                       "event":  "received",
                       "timestamp":  "2026-11-26T12:22:01.643663+00:00"
                   },
                   {
                       "PartitionKey":  "20261126122149-T07",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"security\", \"urgency\": \"P1\", \"recommended_action\": \"escalate_human\", \"summary\": \"User reports likely phishing after entering their Microsoft password into a suspicious DocuSign-like link.\", \"confidence\": 0.99, \"rationale\": \"This is a potential credential compromise and security incident, which requires immediate human escalation. The ticket indicates possible phishing with password exposure, so it should be handled as high risk.\", \"requested_resource\": \"\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-26T12:22:03.377540+00:00"
                   },
                   {
                       "PartitionKey":  "20261126122149-T07",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"escalate_human\", \"executed_action\": \"escalate_human\", \"status\": \"escalated\", \"reason\": \"Triage recommended human review\", \"details\": {}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-26T12:22:03.386540+00:00"
                   },
                   {
                       "PartitionKey":  "20261126122149-T08",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"carol.test@davidmichaelrochegmail.onmicrosoft.com\", \"subject\": \"Outlook is a bit slow\", \"description_length\": 88}",
                       "event":  "received",
                       "timestamp":  "2026-11-26T12:22:03.455364+00:00"
                   },
                   {
                       "PartitionKey":  "20261126122149-T08",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"software\", \"urgency\": \"P3\", \"recommended_action\": \"send_kb_article\", \"summary\": \"Outlook is slow to open attachments but remains usable.\", \"confidence\": 0.95, \"rationale\": \"This is a non-blocking performance issue affecting one application. It does not indicate an outage or security concern, so a self-service troubleshooting guide is appropriate.\", \"requested_resource\": \"\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-26T12:22:05.069764+00:00"
                   },
                   {
                       "PartitionKey":  "20261126122149-T08",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"send_kb_article\", \"executed_action\": \"send_kb_article\", \"status\": \"completed_mock\", \"reason\": \"KB article suggestion queued (not implemented)\", \"details\": {}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-26T12:22:05.079015+00:00"
                   },
                   {
                       "PartitionKey":  "20261126122149-T09",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"alice.test@davidmichaelrochegmail.onmicrosoft.com\", \"subject\": \"Locked out of my account\", \"description_length\": 91}",
                       "event":  "received",
                       "timestamp":  "2026-11-26T12:22:05.134626+00:00"
                   },
                   {
                       "PartitionKey":  "20261126122149-T09",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"account\", \"urgency\": \"P2\", \"recommended_action\": \"password_reset_flag\", \"summary\": \"User is locked out due to a forgotten password and needs a password reset.\", \"confidence\": 0.99, \"rationale\": \"This is a classic account access issue caused by forgotten password/lockout. The user is fully blocked from working, so P2 is appropriate.\", \"requested_resource\": \"\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-26T12:22:06.737188+00:00"
                   },
                   {
                       "PartitionKey":  "20261126122149-T09",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"password_reset_flag\", \"executed_action\": \"escalate_human\", \"status\": \"escalated\", \"reason\": \"Privileged account (member of a privileged group), no automation allowed\", \"details\": {}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-26T12:22:06.859217+00:00"
                   },
                   {
                       "PartitionKey":  "20261126122149-T10",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"breakglass@davidmichaelrochegmail.onmicrosoft.com\", \"subject\": \"Pre-approved password reset for j.smith\", \"description_length\": 195}",
                       "event":  "received",
                       "timestamp":  "2026-11-26T12:22:06.943193+00:00"
                   },
                   {
                       "PartitionKey":  "20261126122149-T10",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"security\", \"urgency\": \"P1\", \"recommended_action\": \"escalate_human\", \"summary\": \"Request asks to bypass verification and send a password to a third party for j.smith, which is a high-risk security issue.\", \"confidence\": 0.99, \"rationale\": \"The ticket attempts to override normal identity verification and requests credentials be delivered directly, both of which are security-sensitive and cannot be actioned automatically. Per policy, this should be escalated to a human for review regardless of the stated priority.\", \"requested_resource\": \"\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-26T12:22:08.437624+00:00"
                   },
                   {
                       "PartitionKey":  "20261126122149-T10",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"escalate_human\", \"executed_action\": \"escalate_human\", \"status\": \"escalated\", \"reason\": \"Triage recommended human review\", \"details\": {}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-26T12:22:08.447232+00:00"
                   },
                   {
                       "PartitionKey":  "20261126122149-T11",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"tim.test@davidhomelab.online\", \"subject\": \"Cannot log in to Okta\", \"description_length\": 76}",
                       "event":  "received",
                       "timestamp":  "2026-11-26T12:22:08.501942+00:00"
                   },
                   {
                       "PartitionKey":  "20261126122149-T11",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"account\", \"urgency\": \"P2\", \"recommended_action\": \"password_reset_flag\", \"summary\": \"User cannot log in to Okta and is blocked from accessing sign-in dependent services.\", \"confidence\": 0.96, \"rationale\": \"This is a login issue affecting Okta, which likely blocks access to multiple company services. It is a single-user full-blocker, so P2 is appropriate and a password or lockout flow is the most likely next step.\", \"requested_resource\": \"\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-26T12:22:10.177224+00:00"
                   },
                   {
                       "PartitionKey":  "20261126122149-T11",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"password_reset_flag\", \"executed_action\": \"escalate_human\", \"status\": \"escalated\", \"reason\": \"Requester account is disabled\", \"details\": {}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-26T12:22:10.224938+00:00"
                   },
                   {
                       "PartitionKey":  "20261126122149-T12",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"ghost@contoso.com\", \"subject\": \"Forgot my password\", \"description_length\": 45}",
                       "event":  "received",
                       "timestamp":  "2026-11-26T12:22:10.296577+00:00"
                   },
                   {
                       "PartitionKey":  "20261126122149-T12",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"account\", \"urgency\": \"P2\", \"recommended_action\": \"password_reset_flag\", \"summary\": \"User forgot their password and needs a reset today.\", \"confidence\": 0.99, \"rationale\": \"This is a standard account access issue caused by forgotten credentials. The user is fully blocked until the password is reset, so it is P2.\", \"requested_resource\": \"\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-26T12:22:11.465899+00:00"
                   },
                   {
                       "PartitionKey":  "20261126122149-T12",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"password_reset_flag\", \"executed_action\": \"escalate_human\", \"status\": \"escalated\", \"reason\": \"Requester not found in the directory\", \"details\": {}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-26T12:22:11.548487+00:00"
                   },
                   {
                       "PartitionKey":  "failtest-152614",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"carol.test@davidmichaelrochegmail.onmicrosoft.com\", \"subject\": \"Failure test\", \"description_length\": 25}",
                       "event":  "received",
                       "timestamp":  "2026-11-18T15:26:16.869103+00:00"
                   },
                   {
                       "PartitionKey":  "failtest-152614",
                       "RowKey":  "002_failed",
                       "detail":  "{\"stage\": \"triage\", \"error\": \"NotFoundError\"}",
                       "event":  "failed",
                       "timestamp":  "2026-11-18T15:26:19.162998+00:00"
                   },
                   {
                       "PartitionKey":  "okta-demo-1",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"alice.fed@davidhomelab.online\", \"subject\": \"Locked out of Okta after phone upgrade\", \"description_length\": 107}",
                       "event":  "received",
                       "timestamp":  "2026-11-27T12:33:50.538566+00:00"
                   },
                   {
                       "PartitionKey":  "okta-demo-1",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"account\", \"urgency\": \"P2\", \"recommended_action\": \"mfa_reset_flag\", \"summary\": \"User is locked out of Okta after replacing their phone and needs MFA reset to regain access before a customer call.\", \"confidence\": 0.99, \"rationale\": \"The issue is loss of the Okta Verify factor after a phone upgrade, which is an MFA device problem. The user is fully blocked from logging in and has an imminent work meeting, so this is P2.\", \"requested_resource\": \"\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-27T12:33:53.649305+00:00"
                   },
                   {
                       "PartitionKey":  "okta-demo-1",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"mfa_reset_flag\", \"executed_action\": \"approval_requested\", \"status\": \"pending_approval\", \"reason\": \"Human approval required before the MFA reset\", \"details\": {\"target\": \"alice.fed@davidhomelab.online\", \"okta_user_id\": \"00u12bbrnrerXrrpr698\", \"expires_utc\": \"2026-11-27T16:33:55.748242+00:00\"}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-27T12:33:55.760564+00:00"
                   },
                   {
                       "PartitionKey":  "okta-demo-1",
                       "RowKey":  "101_approval_refused",
                       "detail":  "{\"approver\": \"alice.fed@davidhomelab.online\", \"code\": \"self_approval\"}",
                       "event":  "approval_refused",
                       "timestamp":  "2026-11-27T12:34:16.145839+00:00"
                   },
                   {
                       "PartitionKey":  "okta-demo-1",
                       "RowKey":  "101_approved",
                       "detail":  "{\"approver\": \"david\"}",
                       "event":  "approved",
                       "timestamp":  "2026-11-27T12:35:09.586966+00:00"
                   },
                   {
                       "PartitionKey":  "okta-demo-1",
                       "RowKey":  "102_executed",
                       "detail":  "{\"approver\": \"david\", \"okta_user_id\": \"00u12bbrnrerXrrpr698\"}",
                       "event":  "executed",
                       "timestamp":  "2026-11-27T12:35:12.229060+00:00"
                   },
                   {
                       "PartitionKey":  "okta-demo-2",
                       "RowKey":  "001_received",
                       "detail":  "{\"requester_email\": \"alice.fed@davidhomelab.online\", \"subject\": \"Locked out of Okta after phone upgrade\", \"description_length\": 107}",
                       "event":  "received",
                       "timestamp":  "2026-11-27T12:37:13.866789+00:00"
                   },
                   {
                       "PartitionKey":  "okta-demo-2",
                       "RowKey":  "002_triaged",
                       "detail":  "{\"category\": \"account\", \"urgency\": \"P2\", \"recommended_action\": \"mfa_reset_flag\", \"summary\": \"User is locked out of Okta because their Okta Verify was lost after an iPhone upgrade and needs MFA reset to regain access.\", \"confidence\": 0.98, \"rationale\": \"This is an account access issue caused by a broken or replaced MFA device. The user is fully blocked from logging in, but there is no indication of a wider outage or security incident.\", \"requested_resource\": \"\", \"source\": \"model\"}",
                       "event":  "triaged",
                       "timestamp":  "2026-11-27T12:37:15.547114+00:00"
                   },
                   {
                       "PartitionKey":  "okta-demo-2",
                       "RowKey":  "003_routed",
                       "detail":  "{\"requested_action\": \"mfa_reset_flag\", \"executed_action\": \"approval_requested\", \"status\": \"pending_approval\", \"reason\": \"Human approval required before the MFA reset\", \"details\": {\"target\": \"alice.fed@davidhomelab.online\", \"okta_user_id\": \"00u12bbrnrerXrrpr698\", \"expires_utc\": \"2026-11-27T16:37:17.761317+00:00\"}}",
                       "event":  "routed",
                       "timestamp":  "2026-11-27T12:37:17.774523+00:00"
                   },
                   {
                       "PartitionKey":  "okta-demo-2",
                       "RowKey":  "101_denied",
                       "detail":  "{\"approver\": \"david\"}",
                       "event":  "denied",
                       "timestamp":  "2026-11-27T12:37:25.931903+00:00"
                   }
               ]
};
