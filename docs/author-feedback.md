# Free questions by email

A reader of the hosted AI Operations Manager library can ask Anna Lubenchenko about one decision, a method they are trying to apply or a result they need help interpreting. Anna replies by email within 14 calendar days of receiving the question. Readers can also use the public GitHub forms to ask a question or report what happened. GitHub replies appear on the issue.

## From a working question to an email

1. Open **Ask the author** in the library, or ask your connected assistant for help writing to the author. For example, “We added a second person to packing and the queue is still growing. Help me write one question about what to measure next.”
2. Review the subject and message in your chat. Include the decision, the few facts the author needs, and a question she can answer. Remove identifying details and internal links.
3. On the contact page, select the email address to open a blank draft, or copy the address into webmail. Check the sender account and signature, paste the wording you approve, and send. The author sees your sending address. Look for the reply in that inbox.

The library sends no email. Opening a draft, sending it, and receiving a reply are separate actions. The operator handles correspondence in their mailbox. A private question can be answered even if the reader gives no permission to use it for any other purpose. Ask separately before reusing a private observation to improve the library. For a marketing case, obtain approval of the final wording and the named publication channel.

From a public case page, choose **Ask about this case**. The contact page names the case and includes its public material ID in the suggested email prompt. You can also copy the ID into the optional material field on GitHub. Email and GitHub open from the same blank links as on the general contact page. The recipient sees the details you choose to include when you send or post your question.

## Configure and verify the mailbox

On Render, set `AOM_FEEDBACK_EMAIL` under the web service’s **Environment** settings; on a self-hosted server, set it in the service environment. Confirm that it holds the mailbox chosen by the receiving operator. Use a monitored mailbox or forwarding alias whose replies will come from the intended account. Configure the operator on an independent installation with `AOM_FEEDBACK_RECIPIENT` and optionally set `AOM_FEEDBACK_PUBLIC_REPO` to its own GitHub repository. Anna’s official instance displays the 14-calendar-day reply time for her mailbox. On another installation, set `AOM_FEEDBACK_14_DAY_REPLY=1` only when the operator offers the same response time. Review the links in the issue templates when publishing a fork. If email is unavailable, the page must only offer the channels actually configured.

From a fresh MCP client, ask how to contact the author and follow the contact link. Check the recipient, fee, reply time and visible address. Open the mail link and verify that the draft has the intended recipient and an empty subject and body. Check manual copying in webmail. To verify delivery, send an agreed test from an independent mailbox, reply from the monitored address, and confirm receipt in the sender’s inbox. Check the actual From and Reply-To, including when forwarding is used.

The recipient monitors incoming mail and replies within the advertised time. To pause free questions, remove the address from the service environment, restart the instance and verify the email offer is hidden. Continue answering questions already received.
