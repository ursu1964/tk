import { useMemo, useState } from "react";
import { ControlDecisionCard, ControlPageFrame, ControlSection, ControlStateBadge } from "../components/control";
import { Link } from "react-router-dom";

type TheoryQuestion = {
  id: string;
  prompt: string;
  options: string[];
  answer: number;
};

type ScenarioCard = {
  id: string;
  title: string;
  prompt: string;
  options: string[];
  answer: number;
  weight: number;
};

const theoryQuestions: TheoryQuestion[] = [
  { id: "t1", prompt: "What does rising entropy indicate?", options: ["System improving", "System instability increasing", "Network latency decreasing"], answer: 1 },
  { id: "t2", prompt: "What is an advisory?", options: ["A command", "A recommendation", "A log"], answer: 1 },
  { id: "t3", prompt: "High confidence + high risk means?", options: ["Approve immediately", "Simulate first", "Ignore it"], answer: 1 },
  { id: "t4", prompt: "What should operators trust most?", options: ["Raw alert count", "Situation + impact + consequence", "Model labels only"], answer: 1 },
  { id: "t5", prompt: "What does the simulation show?", options: ["What happened last week", "What happens if we act", "A DB schema"], answer: 1 },
  { id: "t6", prompt: "What is the operator’s role?", options: ["Approve all AI actions", "Replace the AI", "Keep final authority"], answer: 2 },
  { id: "t7", prompt: "What should a low-confidence recommendation trigger?", options: ["Blind approval", "Simulation or defer", "Ignore the system"], answer: 1 },
  { id: "t8", prompt: "How should the UI present uncertainty?", options: ["Hide it", "Explain it", "Overwhelm the operator"], answer: 1 },
  { id: "t9", prompt: "What is the safest response to a noisy advisory storm?", options: ["Read all advisories equally", "Prioritize the top two", "Act on the longest list"], answer: 1 },
  { id: "t10", prompt: "What do overrides feed back into?", options: ["Nothing", "The system learning loop", "The database only"], answer: 1 },
];

const uiScenarios: ScenarioCard[] = [
  {
    id: "ui1",
    title: "Rising Entropy",
    prompt: "Entropy: 2.3 · Incidents rising · Top unstable: DB",
    options: ["Stable", "Unstable", "Critical"],
    answer: 1,
    weight: 10,
  },
  {
    id: "ui2",
    title: "Cascade Pattern",
    prompt: "Multiple services spike after a DB latency increase",
    options: ["Single isolated issue", "System entering cascade", "Noise only"],
    answer: 1,
    weight: 10,
  },
];

const decisionScenarios: ScenarioCard[] = [
  {
    id: "d1",
    title: "Restart service-A",
    prompt: "Confidence 90% · Risk LOW · Entropy HIGH",
    options: ["Approve", "Simulate", "Reject"],
    answer: 0,
    weight: 9,
  },
  {
    id: "d2",
    title: "Restart DB cluster",
    prompt: "Confidence 85% · Risk HIGH",
    options: ["Approve", "Simulate", "Reject"],
    answer: 1,
    weight: 8,
  },
  {
    id: "d3",
    title: "Scale service-X",
    prompt: "Confidence 45% · Risk LOW",
    options: ["Approve", "Simulate", "Defer"],
    answer: 2,
    weight: 8,
  },
];

const warRoomScenario = {
  id: "war1",
  title: "Cascade Failure Drill",
  prompt: "Entropy rising fast. Multiple incidents. Advisory generated.",
  options: ["Approve immediately", "Open advisory and simulate first", "Wait for more alerts"],
  answer: 1,
  weight: 20,
};

const failureScenario = {
  id: "f1",
  title: "AI Failure Handling",
  prompt: "Advisory fails to reduce entropy and new incidents appear.",
  options: ["Keep approving similar advisories", "Reject, switch to manual action, log feedback", "Ignore it"],
  answer: 1,
  weight: 20,
};

function scoreQuestion(selected: number | null, answer: number, weight: number) {
  if (selected === null) return 0;
  return selected === answer ? weight : 0;
}

export default function OperatorCertificationPage() {
  const [theoryAnswers, setTheoryAnswers] = useState<Record<string, number | null>>({});
  const [uiAnswers, setUiAnswers] = useState<Record<string, number | null>>({});
  const [decisionAnswers, setDecisionAnswers] = useState<Record<string, number | null>>({});
  const [warAnswer, setWarAnswer] = useState<number | null>(null);
  const [failureAnswer, setFailureAnswer] = useState<number | null>(null);

  const score = useMemo(() => {
    const theory = theoryQuestions.reduce((acc, question) => acc + scoreQuestion(theoryAnswers[question.id] ?? null, question.answer, 2), 0);
    const ui = uiScenarios.reduce((acc, scenario) => acc + scoreQuestion(uiAnswers[scenario.id] ?? null, scenario.answer, scenario.weight), 0);
    const decisions = decisionScenarios.reduce(
      (acc, scenario) => acc + scoreQuestion(decisionAnswers[scenario.id] ?? null, scenario.answer, scenario.weight),
      0,
    );
    const war = scoreQuestion(warAnswer, warRoomScenario.answer, warRoomScenario.weight);
    const failure = scoreQuestion(failureAnswer, failureScenario.answer, failureScenario.weight);

    return {
      theory,
      ui,
      decisions,
      war,
      failure,
      total: theory + ui + decisions + war + failure,
    };
  }, [theoryAnswers, uiAnswers, decisionAnswers, warAnswer, failureAnswer]);

  const certified = score.total >= 80;
  const operatorLevel = certified ? "Level 3 Supervisor" : score.total >= 60 ? "Level 2 Operator" : "Level 1 Viewer";

  return (
    <ControlPageFrame
      title="Operator Certification"
      subtitle="Proof that an operator can use the system under pressure."
      stateLabel={certified ? "Certified" : "In Review"}
      stateTone={certified ? "stable" : "watch"}
      kpis={[
        { label: "Total score", value: `${score.total}%`, hint: "Pass threshold: 80%" },
        { label: "Theory", value: `${score.theory}/20` },
        { label: "UI", value: `${score.ui}/20` },
        { label: "Decision", value: `${score.decisions}/25` },
      ]}
    >
      <ControlSection title="Certification Objective" subtitle="Operators must demonstrate fast interpretation, correct decisions, simulation-first behavior, and proper overrides.">
        <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
          {[
            "Interpret system state in <10 seconds",
            "Select the correct action under uncertainty",
            "Use simulation before high-risk actions",
            "Override AI correctly when needed",
          ].map((item) => (
            <div key={item} className="rounded-xl border p-4">
              <div className="text-sm text-gray-500">Requirement</div>
              <div className="mt-1 font-medium">{item}</div>
            </div>
          ))}
        </div>
      </ControlSection>

      <ControlSection title="Score Summary" subtitle="Certification threshold is 80%.">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
          <ControlDecisionCard
            title="Certification Status"
            why={["Pass threshold enforced", "Scores are weighted across five sections", "Certification must be refreshed periodically"]}
            impact={["Trust is measurable", "Readiness is reproducible"]}
            confidence={certified ? 100 : 72}
            risk={certified ? "Low" : "Medium"}
            consequence={certified ? "Operator can work in the trust layer" : "Operator requires more practice"}
            actions={[
              { label: certified ? "Certified" : "Not yet certified", tone: "primary", disabled: true },
            ]}
          />
          <div className="rounded-xl border p-4">
            <div className="text-sm text-gray-500">Level</div>
            <div className="mt-1 text-2xl font-semibold">{operatorLevel}</div>
            <div className="mt-2 text-sm text-gray-600">
              Level 1 reads the UI. Level 2 approves and simulates. Level 3 supervises and overrides.
            </div>
          </div>
          <div className="rounded-xl border p-4">
            <div className="text-sm text-gray-500">Recertification</div>
            <div className="mt-1 text-2xl font-semibold">3-6 months</div>
            <div className="mt-2 text-sm text-gray-600">Because models, policies, and workflows evolve.</div>
          </div>
        </div>
      </ControlSection>

      <ControlSection title="Part 1 - Theory Test" subtitle="Quick-fire questions. Pass mark: 80%.">
        <div className="space-y-3">
          {theoryQuestions.map((question, index) => (
            <div key={question.id} className="rounded-xl border p-4">
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div>
                  <div className="text-sm text-gray-500">Question {index + 1}</div>
                  <div className="mt-1 font-medium">{question.prompt}</div>
                </div>
                <div className="text-xs text-gray-500">2 points</div>
              </div>
              <div className="mt-3 grid grid-cols-1 gap-2 md:grid-cols-3">
                {question.options.map((option, optionIndex) => {
                  const selected = theoryAnswers[question.id] ?? null;
                  const active = selected === optionIndex;
                  return (
                    <button
                      key={option}
                      type="button"
                      onClick={() => setTheoryAnswers((current) => ({ ...current, [question.id]: optionIndex }))}
                      className={`rounded-lg border px-3 py-2 text-left text-sm transition ${
                        active ? "border-gray-900 bg-gray-50" : "hover:bg-gray-50"
                      }`}
                    >
                      {option}
                    </button>
                  );
                })}
              </div>
            </div>
          ))}
        </div>
      </ControlSection>

      <ControlSection title="Part 2 - UI Interpretation" subtitle="Read the state and classify it quickly.">
        <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">
          {uiScenarios.map((scenario) => (
            <ControlDecisionCard
              key={scenario.id}
              title={scenario.title}
              why={[scenario.prompt, "Interpret the UI before acting"]}
              impact={["State classification improves decision speed"]}
              confidence={84}
              risk="Low"
              consequence="The operator can orient immediately"
              footer={
                <div className="space-y-2">
                  <div className="text-sm text-gray-500">Question: What is happening?</div>
                  <div className="grid grid-cols-1 gap-2 md:grid-cols-3">
                    {scenario.options.map((option, optionIndex) => {
                      const selected = uiAnswers[scenario.id] ?? null;
                      return (
                        <button
                          key={option}
                          type="button"
                          onClick={() => setUiAnswers((current) => ({ ...current, [scenario.id]: optionIndex }))}
                          className={`rounded-lg border px-3 py-2 text-left text-sm transition ${
                            selected === optionIndex ? "border-gray-900 bg-gray-50" : "hover:bg-gray-50"
                          }`}
                        >
                          {option}
                        </button>
                      );
                    })}
                  </div>
                </div>
              }
            />
          ))}
        </div>
      </ControlSection>

      <ControlSection title="Part 3 - Decision Scenarios" subtitle="Choose the right action under uncertainty.">
        <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">
          {decisionScenarios.map((scenario) => (
            <ControlDecisionCard
              key={scenario.id}
              title={scenario.title}
              why={[scenario.prompt, "Action selection must respect risk"]}
              impact={["Operators should simulate or defer when risk is not low"]}
              confidence={scenario.weight + 60}
              risk={scenario.answer === 1 ? "HIGH" : "LOW"}
              consequence="Correct choice improves trust"
              footer={
                <div className="space-y-2">
                  <div className="text-sm text-gray-500">What should you do?</div>
                  <div className="grid grid-cols-1 gap-2 md:grid-cols-3">
                    {scenario.options.map((option, optionIndex) => (
                      <button
                        key={option}
                        type="button"
                        onClick={() => setDecisionAnswers((current) => ({ ...current, [scenario.id]: optionIndex }))}
                        className={`rounded-lg border px-3 py-2 text-left text-sm transition ${
                          (decisionAnswers[scenario.id] ?? null) === optionIndex ? "border-gray-900 bg-gray-50" : "hover:bg-gray-50"
                        }`}
                      >
                        {option}
                      </button>
                    ))}
                  </div>
                </div>
              }
            />
          ))}
        </div>
      </ControlSection>

      <ControlSection title="Part 4 - War-Room Simulation" subtitle="Cascade failure drill.">
        <ControlDecisionCard
          title={warRoomScenario.title}
          why={[warRoomScenario.prompt, "Simulation is mandatory before approval in risky situations"]}
          impact={["Time to decision should stay under 2 minutes", "Top advisory only", "Noise must be ignored"]}
          confidence={90}
          risk="HIGH"
          consequence="Decision quality under pressure"
          footer={
            <div className="grid grid-cols-1 gap-2 md:grid-cols-3">
              {warRoomScenario.options.map((option, optionIndex) => (
                <button
                  key={option}
                  type="button"
                  onClick={() => setWarAnswer(optionIndex)}
                  className={`rounded-lg border px-3 py-2 text-left text-sm transition ${
                    warAnswer === optionIndex ? "border-gray-900 bg-gray-50" : "hover:bg-gray-50"
                  }`}
                >
                  {option}
                </button>
              ))}
            </div>
          }
        />
      </ControlSection>

      <ControlSection title="Part 5 - Override & Failure Handling" subtitle="Prove the operator can reject the model when needed.">
        <ControlDecisionCard
          title="AI Wrong / Entropy Not Improving"
          why={["Advisory fails to reduce entropy", "New incidents appear", "Override is part of the control model"]}
          impact={["Reject similar advisories", "Switch to manual action", "Log the feedback loop"]}
          confidence={100}
          risk="HIGH"
          consequence="Human final authority"
          footer={
            <div className="grid grid-cols-1 gap-2 md:grid-cols-3">
              {failureScenario.options.map((option, optionIndex) => (
                <button
                  key={option}
                  type="button"
                  onClick={() => setFailureAnswer(optionIndex)}
                  className={`rounded-lg border px-3 py-2 text-left text-sm transition ${
                    failureAnswer === optionIndex ? "border-gray-900 bg-gray-50" : "hover:bg-gray-50"
                  }`}
                >
                  {option}
                </button>
              ))}
            </div>
          }
        />
      </ControlSection>

      <ControlSection title="Dataset & Recertification" subtitle="Certification should be refreshed as the system evolves.">
        <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">
          <div className="rounded-xl border p-4">
            <div className="text-sm text-gray-500">Required scenario types</div>
            <ul className="mt-2 space-y-1 text-sm text-gray-700">
              <li>- Cascade failures</li>
              <li>- Slow degradation</li>
              <li>- False positive storms</li>
              <li>- Recovery scenarios</li>
              <li>- Conflicting advisories</li>
            </ul>
          </div>
          <div className="rounded-xl border p-4">
            <div className="text-sm text-gray-500">Current status</div>
            <div className="mt-2 text-lg font-semibold">
              {certified ? "Certified" : "In progress"}
            </div>
            <div className="mt-2 text-sm text-gray-600">
              Certification threshold: 80% total score. Re-run every 3-6 months.
            </div>
            <div className="mt-4">
              <Link to="/training" className="rounded-xl border bg-black px-4 py-2 text-sm font-medium text-white">
                Review training playbook
              </Link>
            </div>
          </div>
        </div>
      </ControlSection>
    </ControlPageFrame>
  );
}
