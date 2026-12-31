# A2A and MCP compliance review

**Review date:** 31 December 2026  
**Scenario:** 13, Smart Courseware and Instructional Design  
**Source:** Hong Kong AI Agents Challenge Participant Handbook, pages 9–11 and 17–20

## Finding

The Scenario 13 functional threshold on handbook page 11 requires four capabilities to be encapsulated as independent MCP tools.

- Curriculum alignment
- Lesson plan generation
- Interactive questions
- PPTX generation

The same page lists **A2A/MCP compliance** as an evaluation focus. It does not state that an A2A protocol endpoint is a first-round submission requirement for Scenario 13.

The handbook uses explicit A2A orchestration language in other scenarios, including the end-to-end picture-book workflow on page 9. That wording is absent from the Scenario 13 functional threshold.

## VeriLesson evidence

- Four independent stdio MCP servers exist for curriculum, planning, assessment and editable courseware.
- An independent MCP client test discovers 13 tools and calls all four servers.
- The Judge Demo uses the same offline workflow and passes the READY gate after content and slide review.
- The repository does not claim A2A compliance and does not include an A2A endpoint or agent card.

## Decision

**Status: MCP demonstrated. A2A requirement unconfirmed.**

The proposal should describe the verified MCP tool architecture and avoid the phrase “A2A compliant” until the organiser confirms that Scenario 13 requires it in round one. If BTC confirms a requirement, implement a small, testable A2A adapter after preserving the current MCP contracts.

## Reviewer action

Ask the organiser whether “A2A/MCP compliance” is an evaluation preference or a mandatory protocol requirement for Scenario 13 first-round submissions. Keep the current MOCK Judge Demo as the fallback while waiting for that answer.
