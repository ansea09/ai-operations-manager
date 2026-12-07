"""Public contact options offered by this installation's operator."""
from dataclasses import dataclass
from html import escape
import logging
import os
import re


OFFICIAL_REPO = 'ansea09/ai-operations-manager'
GITHUB_REPO = re.compile(r'[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?/[A-Za-z0-9_.-]{1,100}')
EMAIL_LOCAL = re.compile(r'[A-Za-z0-9_+-]+(?:\.[A-Za-z0-9_+-]+)*')
EMAIL_DOMAIN = re.compile(r'(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+[A-Za-z]{2,63}')
REPLY_WINDOW = 'within 14 calendar days of receiving your email'
MATERIAL_LABELS = {'case': 'case', 'guide': 'guide', 'model': 'model', 'pattern': 'method', 'tradeoff': 'trade-off'}


def _valid_mailbox(address):
    local, _, domain = address.partition('@')
    return (len(local) <= 64 and len(address) <= 254 and
            EMAIL_LOCAL.fullmatch(local) and EMAIL_DOMAIN.fullmatch(domain))


@dataclass(frozen=True)
class FeedbackRoutes:
    recipient: str
    repo: str
    email: str
    reply_within_14_days: bool

    @classmethod
    def from_environment(cls, *, official):
        recipient = os.environ.get('AOM_FEEDBACK_RECIPIENT', 'Anna Lubenchenko' if official else '').strip()
        if not recipient or not recipient.isprintable() or len(recipient) > 100:
            return cls('', '', '', False)
        repo = os.environ.get('AOM_FEEDBACK_PUBLIC_REPO', OFFICIAL_REPO if official else '').strip()
        if repo and (not GITHUB_REPO.fullmatch(repo) or repo.split('/')[1] in ('.', '..')):
            logging.warning('Invalid feedback repository. The GitHub feedback option is unavailable.')
            repo = ''
        email = os.environ.get('AOM_FEEDBACK_EMAIL', '').strip()
        if email and not _valid_mailbox(email):
            logging.warning('Invalid feedback address. The email option is unavailable.')
            email = ''
        reply_within_14_days = ((official and recipient == 'Anna Lubenchenko') or
                                os.environ.get('AOM_FEEDBACK_14_DAY_REPLY', '').strip() == '1')
        return cls(recipient, repo, email, reply_within_14_days)

    @property
    def enabled(self):
        return bool(self.repo or self.email)

    @property
    def contact_label(self):
        return 'Ask the author' if self.recipient == 'Anna Lubenchenko' else 'Ask the operator'

    def guidance(self, origin):
        if not self.enabled or not origin:
            return ''
        options = ''
        if self.email:
            options = 'The free email address is ' + self.email + '. Replies go to the sender’s inbox. '
            if self.reply_within_14_days:
                options += 'Expect a written reply ' + REPLY_WINDOW + '. '
        if self.repo:
            options += 'GitHub questions and outcome reports are public. '
        return ('When the user wants to contact ' + self.recipient + ' or share an outcome, offer to write the message '
                'together in this chat. If asked to write it, give a subject and short body in the user’s language now. '
                'Use only facts the user can share, omit identifiers and end with one question about the decision. '
                + options + 'Give ' + origin + '/feedback so the user can review and send the message themselves.')

    def page(self, anchor, material=None):
        if not self.enabled:
            return ('<article class="info-page"><h1>Contact the operator</h1>'
                    '<p>Ask the person who provided this installation how to get in touch.</p></article>')
        recipient = escape(self.recipient)
        content = (
            '<article class="info-page"><h1>' + self.contact_label + '</h1>'
            '<aside class="privacy-note" aria-label="No personal data processing">'
            '<p class="privacy-note-title">Keep personal and confidential data out of feedback</p>'
            '<p>This page has no server-side web forms. Do not send personal data, names, company identifiers, '
            'or confidential records through public GitHub Issues or local email.</p></aside>'
        )
        mention = ''
        github_hint = ''
        if material is not None:
            material_id = escape(material['id'])
            label = MATERIAL_LABELS[material['kind']]
            content += ('<p>Your question is about the ' + label + ' <strong>' + escape(material['title']) +
                        '</strong> (<code>' + material_id + '</code>).</p>')
            mention = 'Mention the public AOM ' + label + ' ' + material_id + '. '
            github_hint = ' You can enter <code>' + material_id + '</code> in the optional material field.'
        if self.email:
            reply_time = ' Expect a written reply ' + REPLY_WINDOW + '.' if self.reply_within_14_days else ''
            content += ('<section id="private"><h2>Ask a question by email for free</h2><p>Describe the decision you face, '
                        'anything you have already tried and one question you would like ' + recipient + ' to answer.' + reply_time + '</p>'
                        '<p>' + recipient + ' will see your message and your sending address. '
                        'Your email providers handle the correspondence. Do not send personal data, names, '
                        'company identifiers, or confidential records in your email.</p>'
                        '<details><summary>Draft the email with your AI assistant</summary>'
                        '<p>In the chat where you worked on the case, ask:</p><blockquote>'
                        'Help me write to ' + recipient + ' about the decision we discussed. ' + mention + 'Suggest a subject and a short '
                        'email in my language. Use only details I can share and finish with one question about what to do next. '
                        'Show me the draft so I can edit it.</blockquote></details>'
                        '<p>Open a blank email to ' + anchor('mailto:' + self.email, self.email) +
                        ', or copy the address into your email app. Paste the draft or write your own, review it and send it. '
                        'Look for the reply in the same email thread.</p>'
                        '<p>Your question is for this conversation. You can separately agree to share an observation to improve the library. '
                        'Publishing a case requires your approval of the text and where it will appear.</p></section>')
        else:
            content += '<p id="private">Private email is unavailable on this installation. Keep confidential details in your own records.</p>'
        if self.repo:
            base = 'https://github.com/' + self.repo + '/issues/new?template='
            content += ('<section id="public"><h2>Public questions and feedback on GitHub</h2>'
                        '<p>Your profile, question and replies are public. Share only an example everyone may read, '
                        'and never include personal data, names, company identifiers, or confidential records. '
                        'Return to the same issue for any replies.' + github_hint + '</p><p>' +
                        anchor(base + 'question.yml', 'Ask a public question') + ' · ' +
                        anchor(base + 'outcome.yml', 'Report a problem or share an outcome') + '</p></section>')
        return content + '</article>'
