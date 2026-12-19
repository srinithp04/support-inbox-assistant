# Support Inbox Assistant

We built a local support inbox assistant that reads the supplied dataset without changing the source records. The separately verified private evaluation processed all 24 emails and produced a review summary and draft replies.

The assistant matches ticket references to the service export, classifies messages by intent and priority, and prepares factual drafts where the recorded ticket information supports a response. It routes sensitive, urgent, uncertain and non-service cases for human review.

## Results and safeguards

The supplied inbox produced **8 draft replies** and **16 human-review cases**. All **10 automated tests passed**.

The application sends no emails and makes no external API calls. It redacts common Aadhaar and phone-number formats and omits raw email bodies from its outputs. A reviewer should verify each draft and the requester’s identity before sending a reply.

## Limitations and next steps

Classification uses rules tailored to the supplied examples. The ticket export is a snapshot and does not establish live technician availability. Ambiguous or missing ticket references require human attention. Redaction covers common formats and may miss other personal information.

We recommend a pilot with a human reviewer. Collect corrections and measure classification accuracy and review time before considering expansion to the approximately 1,800 emails per week described in the client brief.
