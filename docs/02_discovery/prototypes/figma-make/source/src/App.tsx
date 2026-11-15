import { useState, type FormEvent, type ReactNode } from "react";

type IconName =
  | "home"
  | "briefcase"
  | "target"
  | "users"
  | "calendar"
  | "insights"
  | "settings"
  | "search"
  | "bell"
  | "chevron"
  | "arrow"
  | "clock"
  | "check"
  | "pause"
  | "plus"
  | "x"
  | "tag"
  | "user"
  | "link"
  | "flag";

function Icon({
  name,
  size = 18,
  className = "",
}: {
  name: IconName;
  size?: number;
  className?: string;
}) {
  const paths: Record<IconName, ReactNode> = {
    home: (
      <>
        <path d="m3 10 9-7 9 7" />
        <path d="M5 9v11h14V9M9 20v-6h6v6" />
      </>
    ),
    briefcase: (
      <>
        <rect x="3" y="7" width="18" height="13" rx="2" />
        <path d="M8 7V4h8v3M3 12h18M10 12v2h4v-2" />
      </>
    ),
    target: (
      <>
        <circle cx="12" cy="12" r="9" />
        <circle cx="12" cy="12" r="5" />
        <circle cx="12" cy="12" r="1" />
      </>
    ),
    users: (
      <>
        <path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2" />
        <circle cx="9" cy="7" r="4" />
        <path d="M17 11a4 4 0 0 0 0-8M22 21v-2a4 4 0 0 0-3-3.87" />
      </>
    ),
    calendar: (
      <>
        <rect x="3" y="5" width="18" height="16" rx="2" />
        <path d="M16 3v4M8 3v4M3 10h18" />
      </>
    ),
    insights: (
      <>
        <path d="M4 19V9M10 19V5M16 19v-7M22 19V3" />
      </>
    ),
    settings: (
      <>
        <circle cx="12" cy="12" r="3" />
        <path d="M19.4 15a1.7 1.7 0 0 0 .34 1.88l.06.06-2.83 2.83-.06-.06a1.7 1.7 0 0 0-1.88-.34 1.7 1.7 0 0 0-1.03 1.56V21h-4v-.08A1.7 1.7 0 0 0 9 19.37a1.7 1.7 0 0 0-1.88.34l-.06.06-2.83-2.83.06-.06A1.7 1.7 0 0 0 4.63 15 1.7 1.7 0 0 0 3.08 14H3v-4h.08A1.7 1.7 0 0 0 4.63 9a1.7 1.7 0 0 0-.34-1.88l-.06-.06 2.83-2.83.06.06A1.7 1.7 0 0 0 9 4.63a1.7 1.7 0 0 0 1-1.55V3h4v.08A1.7 1.7 0 0 0 15 4.63a1.7 1.7 0 0 0 1.88-.34l.06-.06 2.83 2.83-.06.06A1.7 1.7 0 0 0 19.37 9c.14.4.52.98 1.55 1H21v4h-.08c-1.03.02-1.41.6-1.52 1Z" />
      </>
    ),
    search: (
      <>
        <circle cx="11" cy="11" r="7" />
        <path d="m20 20-4-4" />
      </>
    ),
    bell: (
      <>
        <path d="M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9M14 21h-4" />
      </>
    ),
    chevron: <path d="m9 18 6-6-6-6" />,
    arrow: <path d="m5 12 14 0m-5-5 5 5-5 5" />,
    clock: (
      <>
        <circle cx="12" cy="12" r="9" />
        <path d="M12 7v5l3 2" />
      </>
    ),
    check: <path d="m5 12 4 4L19 6" />,
    pause: (
      <>
        <path d="M9 8v8M15 8v8" />
        <circle cx="12" cy="12" r="9" />
      </>
    ),
    plus: <path d="M12 5v14M5 12h14" />,
    x: <path d="m6 6 12 12M18 6 6 18" />,
    tag: (
      <>
        <path d="M20 13 13 20l-9-9V4h7l9 9Z" />
        <circle cx="8.5" cy="8.5" r="1" />
      </>
    ),
    user: (
      <>
        <circle cx="12" cy="8" r="4" />
        <path d="M4 21a8 8 0 0 1 16 0" />
      </>
    ),
    link: (
      <>
        <path d="M10 13a5 5 0 0 0 7.5.5l2-2a5 5 0 0 0-7-7l-1 1" />
        <path d="M14 11a5 5 0 0 0-7.5-.5l-2 2a5 5 0 0 0 7 7l1-1" />
      </>
    ),
    flag: (
      <>
        <path d="M5 21V4" />
        <path d="M5 5h11l-2 4 2 4H5" />
      </>
    ),
  };
  return (
    <svg
      className={className}
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden
    >
      {paths[name]}
    </svg>
  );
}

const navPrimary = [
  ["Today", "home"],
  ["Trabajo", "briefcase"],
  ["Objetivos", "target"],
  ["Personas", "users"],
  ["Calendario", "calendar"],
] as const;

interface Tracking {
  date: string;
  observation: string;
  next?: string;
}

const initialTrackings: Tracking[] = [
  {
    date: "14 NOV",
    observation: "Daniel confirma que Operaciones está revisando los permisos.",
    next: "16 nov",
  },
  {
    date: "12 NOV",
    observation: "Accesos solicitados. Pendiente de confirmación de Operaciones.",
    next: "14 nov",
  },
  { date: "8 NOV", observation: "Solicitud inicial realizada." },
];

function Sidebar() {
  return (
    <aside className="sidebar">
      <div className="brand">
        <div className="brand-mark">G</div>
        <span>GELM</span>
      </div>
      <div className="workspace">
        <div className="avatar avatar-small">GM</div>
        <div>
          <strong>Mi espacio</strong>
          <span>Personal</span>
        </div>
        <Icon name="chevron" size={14} />
      </div>
      <nav className="nav-main" aria-label="Navegación principal">
        <p className="nav-label">ESPACIO</p>
        {navPrimary.map(([label, icon]) => (
          <button key={label} className={label === "Today" ? "nav-item active" : "nav-item"}>
            <Icon name={icon} />
            <span>{label}</span>
            {label === "Today" && <span className="nav-count">4</span>}
          </button>
        ))}
      </nav>
      <nav className="nav-secondary">
        <p className="nav-label">MÁS</p>
        <button className="nav-item">
          <Icon name="insights" />
          <span>Insights</span>
        </button>
        <button className="nav-item">
          <Icon name="settings" />
          <span>Configuración</span>
        </button>
      </nav>
      <div className="sidebar-footer">
        <div className="avatar">GM</div>
        <div>
          <strong>Gabriel Moreno</strong>
          <span>Cuenta personal</span>
        </div>
        <button aria-label="Opciones">•••</button>
      </div>
    </aside>
  );
}

function Status({
  tone,
  children,
}: {
  tone: "amber" | "teal" | "green" | "red" | "gray";
  children: ReactNode;
}) {
  return <span className={`status status-${tone}`}>{children}</span>;
}

function FocusCard({
  kind,
  title,
  meta,
  reasons,
  action,
  onOpen,
  onSnooze,
  snoozedUntil,
}: {
  kind: "task" | "goal" | "person";
  title: string;
  meta?: ReactNode;
  reasons: string[];
  action: string;
  onOpen?: () => void;
  onSnooze?: (until: string) => void;
  snoozedUntil?: string;
}) {
  const [snoozeOpen, setSnoozeOpen] = useState(false);
  const [choosingDate, setChoosingDate] = useState(false);
  const [customDate, setCustomDate] = useState("2026-11-18");
  const icon = kind === "task" ? "check" : kind === "goal" ? "target" : "user";
  const labels = { task: "TAREA", goal: "OBJETIVO", person: "PERSONA" };
  const snooze = (until: string) => {
    onSnooze?.(until);
    setSnoozeOpen(false);
    setChoosingDate(false);
  };
  return (
    <article className={`focus-card ${kind === "task" ? "focus-primary" : ""}`}>
      <div className="focus-head">
        <div className={`entity-icon entity-${kind}`}>
          <Icon name={icon} size={17} />
        </div>
        <span className="eyebrow">{labels[kind]}</span>
        {meta}
      </div>
      <button className="focus-title" onClick={onOpen}>
        {title}
      </button>
      <div className="why-label">Te mostramos esto porque</div>
      <ul className="reason-list">
        {reasons.map((reason) => (
          <li key={reason}>
            <span
              className={
                kind === "task" && reason.toLowerCase().includes("vencid")
                  ? "reason-dot overdue"
                  : "reason-dot"
              }
            />
            {reason}
          </li>
        ))}
      </ul>
      {kind === "task" && (
        <div className="next-action">
          <span>PRÓXIMA ACCIÓN</span>
          <p>Preguntar a Daniel por la validación de accesos.</p>
        </div>
      )}
      <div className="focus-actions">
        <button className="btn-primary" onClick={onOpen}>
          {action}
          <Icon name="arrow" size={15} />
        </button>
        {kind === "task" && (
          <div className="snooze-control">
            <button
              className="btn-quiet"
              aria-expanded={snoozeOpen}
              onClick={() => setSnoozeOpen((open) => !open)}
            >
              <Icon name="clock" size={15} />
              Posponer
            </button>
            {snoozeOpen && (
              <div className="snooze-menu">
                <span>VOLVER A MOSTRAR</span>
                {["Más tarde hoy", "Mañana", "Próxima semana"].map((option) => (
                  <button key={option} onClick={() => snooze(option)}>
                    {option}
                  </button>
                ))}
                <button onClick={() => setChoosingDate(true)}>Elegir fecha</button>
                {choosingDate && (
                  <div className="snooze-date">
                    <input
                      type="date"
                      value={customDate}
                      onChange={(event) => setCustomDate(event.target.value)}
                    />
                    <button
                      aria-label="Confirmar fecha"
                      onClick={() => {
                        const formatted = new Intl.DateTimeFormat("es-ES", {
                          day: "numeric",
                          month: "short",
                          timeZone: "UTC",
                        })
                          .format(new Date(`${customDate}T00:00:00Z`))
                          .replace(".", "");
                        snooze(formatted);
                      }}
                    >
                      <Icon name="check" size={14} />
                    </button>
                  </div>
                )}
              </div>
            )}
          </div>
        )}
      </div>
      {kind === "task" && snoozedUntil && (
        <div className="snoozed-note">
          <Icon name="clock" size={13} />
          Seguimiento pospuesto: <strong>{snoozedUntil}</strong>
        </div>
      )}
    </article>
  );
}

function Today({
  onOpenTask,
  onPrepareConversation,
}: {
  onOpenTask: () => void;
  onPrepareConversation: () => void;
}) {
  const [reviewed, setReviewed] = useState<string[]>([]);
  const [rescheduled, setRescheduled] = useState(false);
  const [snoozedUntil, setSnoozedUntil] = useState<string>();
  const taskReasons = [
    "Esperando confirmación de Operaciones desde hace 4 días",
    ...(!snoozedUntil ? ["Seguimiento vencido ayer"] : []),
    "Fecha límite dentro de 2 días",
    "Afecta al objetivo “Entorno Atlas operativo”",
  ];
  return (
    <main className="main">
      <header className="topbar">
        <div className="breadcrumbs">
          <span>Mi espacio</span>
          <Icon name="chevron" size={13} />
          <strong>Today</strong>
        </div>
        <div className="top-actions">
          <button className="search">
            <Icon name="search" size={17} />
            Buscar en GELM <kbd>⌘ K</kbd>
          </button>
          <button className="icon-button" aria-label="Notificaciones">
            <Icon name="bell" size={19} />
            <span className="notification-dot" />
          </button>
          <div className="avatar avatar-top">GM</div>
        </div>
      </header>

      <div className="content">
        <section className="page-heading">
          <div>
            <p className="date">LUNES, 16 DE NOVIEMBRE</p>
            <h1>¿Qué requiere mi atención?</h1>
            <p className="subtitle">
              Una vista razonada de lo que importa ahora, no todo lo que tienes pendiente.
            </p>
          </div>
          <button className="view-control">
            Vista de hoy <Icon name="chevron" size={14} />
          </button>
        </section>

        <section>
          <div className="section-title">
            <div>
              <h2>Focus now</h2>
              <span>3 asuntos seleccionados</span>
            </div>
            <p>
              <span className="pulse-dot" />
              Actualizado ahora
            </p>
          </div>
          <div className="focus-grid">
            <FocusCard
              kind="task"
              title="Desbloquear validación del entorno Atlas"
              meta={<Status tone="red">Alta</Status>}
              reasons={taskReasons}
              action="Abrir"
              onOpen={onOpenTask}
              onSnooze={setSnoozedUntil}
              snoozedUntil={snoozedUntil}
            />
            <FocusCard
              kind="goal"
              title="Entorno Atlas operativo"
              meta={<Status tone="amber">En riesgo</Status>}
              reasons={[
                "Próximo hito dentro de 6 días",
                "Una tarea crítica permanece en espera",
                "Última revisión realizada hace 5 días",
              ]}
              action="Revisar objetivo"
            />
            <FocusCard
              kind="person"
              title="Laura Martín"
              reasons={[
                "1:1 mañana a las 10:00",
                "2 seguimientos pendientes",
                "3 temas relacionados con tareas activas",
              ]}
              action="Preparar conversación"
              onOpen={onPrepareConversation}
            />
          </div>
        </section>

        <div className="dashboard-grid">
          <div className="dashboard-main">
            <section className="panel">
              <div className="panel-head">
                <div>
                  <h2>Seguimientos</h2>
                  <p>Asuntos que necesitan una nueva revisión</p>
                </div>
                <button className="text-button">
                  Ver histórico <Icon name="arrow" size={14} />
                </button>
              </div>
              <div className="follow-list">
                <div className={`follow-row ${reviewed.includes("access") ? "is-done" : ""}`}>
                  <div className="entity-icon entity-task">
                    <Icon name="pause" size={16} />
                  </div>
                  <div className="follow-info">
                    <button onClick={onOpenTask}>Acceso al entorno de integración</button>
                    <span>Esperando respuesta de Daniel</span>
                  </div>
                  <div className="follow-date">
                    <span>ÚLTIMO SEGUIMIENTO</span>
                    <strong>10 nov</strong>
                  </div>
                  <div className="follow-date review-due">
                    <span>REVISAR</span>
                    <strong>{reviewed.includes("access") ? "Revisado" : "Hoy"}</strong>
                  </div>
                  <div className="row-actions">
                    <button
                      title="Marcar como revisado"
                      onClick={() => setReviewed((v) => [...v, "access"])}
                    >
                      <Icon name="check" size={16} />
                    </button>
                    <button title="Abrir" onClick={onOpenTask}>
                      <Icon name="chevron" size={17} />
                    </button>
                  </div>
                </div>
                <div className={`follow-row ${reviewed.includes("testing") ? "is-done" : ""}`}>
                  <div className="entity-icon entity-goal">
                    <Icon name="target" size={16} />
                  </div>
                  <div className="follow-info">
                    <button>Disponibilidad para pruebas</button>
                    <span>Relacionado con Objetivo Atlas</span>
                  </div>
                  <div className="follow-date">
                    <span>ÚLTIMO SEGUIMIENTO</span>
                    <strong>11 nov</strong>
                  </div>
                  <div className="follow-date">
                    <span>REVISAR</span>
                    <button className="date-change" onClick={() => setRescheduled(!rescheduled)}>
                      {rescheduled ? "18 nov" : "Mañana"} <Icon name="chevron" size={12} />
                    </button>
                  </div>
                  <div className="row-actions">
                    <button
                      title="Marcar como revisado"
                      onClick={() => setReviewed((v) => [...v, "testing"])}
                    >
                      <Icon name="check" size={16} />
                    </button>
                    <button title="Abrir">
                      <Icon name="chevron" size={17} />
                    </button>
                  </div>
                </div>
              </div>
            </section>

            <section className="panel">
              <div className="panel-head">
                <div>
                  <h2>Resultados importantes</h2>
                  <p>Objetivos activos que conviene mantener a la vista</p>
                </div>
                <button className="text-button">
                  Todos los objetivos <Icon name="arrow" size={14} />
                </button>
              </div>
              <div className="goals-grid">
                <article className="goal-row">
                  <div className="goal-top">
                    <div>
                      <span className="eyebrow">PROYECTO ATLAS</span>
                      <h3>Entorno Atlas operativo</h3>
                    </div>
                    <Status tone="amber">En riesgo</Status>
                  </div>
                  <div className="metric-name">Cobertura de validación</div>
                  <div className="progress-labels">
                    <span>
                      Inicial <strong>20%</strong>
                    </span>
                    <span>
                      Actual <strong>65%</strong>
                    </span>
                    <span>
                      Objetivo <strong>100%</strong>
                    </span>
                  </div>
                  <div className="progress">
                    <span style={{ width: "65%" }} />
                  </div>
                  <div className="goal-footer">
                    <span>
                      <Icon name="calendar" size={14} />
                      Próxima evaluación: <strong>20 nov</strong>
                    </span>
                    <span>Actualizado 14 nov</span>
                  </div>
                </article>
                <article className="goal-row">
                  <div className="goal-top">
                    <div>
                      <span className="eyebrow">PERSONAL</span>
                      <h3>Mejorar planificación semanal</h3>
                    </div>
                    <Status tone="green">En buen camino</Status>
                  </div>
                  <div className="metric-name">Compromisos semanales completados</div>
                  <div className="progress-labels">
                    <span>
                      Inicial <strong>68%</strong>
                    </span>
                    <span>
                      Actual <strong>82%</strong>
                    </span>
                    <span>
                      Objetivo <strong>85%</strong>
                    </span>
                  </div>
                  <div className="progress green">
                    <span style={{ width: "82%" }} />
                  </div>
                  <div className="goal-footer">
                    <span>
                      <Icon name="calendar" size={14} />
                      Próxima evaluación: <strong>23 nov</strong>
                    </span>
                    <span>Actualizado 13 nov</span>
                  </div>
                </article>
              </div>
            </section>
          </div>

          <aside className="dashboard-side">
            <section className="panel compact-panel">
              <div className="panel-head">
                <div>
                  <h2>Personas con las que hablar</h2>
                  <p>Conversaciones con contexto pendiente</p>
                </div>
              </div>
              <div className="people-list">
                {[
                  ["LM", "Laura Martín", "1:1 mañana", "3 temas", "teal"],
                  ["DR", "Daniel Ruiz", "Seguimiento pendiente", "Hoy", "amber"],
                  ["ET", "Elena Torres", "Decisión pendiente", "Relacionada con Atlas", "purple"],
                ].map(([initials, name, why, detail, tone]) => (
                  <button className="person-row" key={name}>
                    <div className={`avatar person-avatar ${tone}`}>{initials}</div>
                    <div>
                      <strong>{name}</strong>
                      <span>
                        {why} <i>·</i> {detail}
                      </span>
                    </div>
                    <Icon name="chevron" size={16} />
                  </button>
                ))}
              </div>
            </section>
            <section className="panel compact-panel upcoming">
              <div className="panel-head">
                <div>
                  <h2>Próximamente</h2>
                  <p>Los siguientes compromisos</p>
                </div>
              </div>
              <div className="timeline-mini">
                <div className="day">
                  <span className="day-label">HOY</span>
                  <div className="event">
                    <i />
                    <span>
                      <strong>Seguimiento con Daniel</strong>
                      <small>10:30 · Seguimiento</small>
                    </span>
                  </div>
                  <div className="event">
                    <i />
                    <span>
                      <strong>Revisar arquitectura</strong>
                      <small>15:00 · Tarea</small>
                    </span>
                  </div>
                </div>
                <div className="day">
                  <span className="day-label">MAÑANA</span>
                  <div className="event">
                    <i />
                    <span>
                      <strong>1:1 con Laura</strong>
                      <small>10:00 · Evento</small>
                    </span>
                  </div>
                  <div className="event">
                    <i />
                    <span>
                      <strong>Demo Atlas</strong>
                      <small>16:30 · Evento</small>
                    </span>
                  </div>
                </div>
                <div className="day">
                  <span className="day-label">VIERNES</span>
                  <div className="event milestone">
                    <div className="flag-box">
                      <Icon name="flag" size={14} />
                    </div>
                    <span>
                      <strong>Validación del entorno</strong>
                      <small>Hito · Proyecto Atlas</small>
                    </span>
                  </div>
                </div>
              </div>
            </section>
          </aside>
        </div>
      </div>
    </main>
  );
}

type ConversationSource = "person" | "task" | "goal" | "related";

interface ConversationItem {
  id: string;
  title: string;
  source: ConversationSource;
  sourceLabel: string;
  reason: string;
  context: string;
  review?: string;
  isNew?: boolean;
}

interface PersonTracking {
  date: string;
  observation: string;
  next?: string;
  source: string;
}

const initialConversationItems: ConversationItem[] = [
  {
    id: "work-distribution",
    title: "Preguntar cómo está funcionando la nueva distribución del trabajo.",
    source: "person",
    sourceLabel: "Seguimiento personal",
    reason: "La fecha de próxima revisión ha llegado.",
    context:
      "En la última conversación comentó que las interrupciones estaban dificultando la planificación.",
    review: "Hoy",
  },
  {
    id: "atlas-availability",
    title: "Disponibilidad para las pruebas de Atlas.",
    source: "task",
    sourceLabel: "Tarea",
    reason: "Laura está relacionada con una tarea activa que espera confirmación.",
    context: "Pendiente de confirmar disponibilidad para las pruebas de validación.",
  },
  {
    id: "atlas-participation",
    title: "Participación en la validación del entorno.",
    source: "goal",
    sourceLabel: "Objetivo Atlas",
    reason: "Puede ayudar a aclarar su participación antes del próximo hito de validación.",
    context: "“Entorno Atlas operativo” está En riesgo.",
  },
];

const initialPersonTrackings: PersonTracking[] = [
  {
    date: "14 NOV",
    observation:
      "En la última conversación comentó que las interrupciones estaban dificultando la planificación.",
    next: "15 nov",
    source: "Laura Martín · Persona",
  },
  {
    date: "30 OCT",
    observation: "Interés en participar más directamente en actividades de validación.",
    source: "Laura Martín · Persona",
  },
];

function ConversationSourceIcon({ source }: { source: ConversationSource }) {
  const icon =
    source === "person"
      ? "user"
      : source === "task"
        ? "check"
        : source === "goal"
          ? "target"
          : "link";
  return (
    <div className={`entity-icon entity-${source}`}>
      <Icon name={icon} size={16} />
    </div>
  );
}

function AddConversationTracking({
  onClose,
  onSave,
}: {
  onClose: () => void;
  onSave: (observation: string, next: string, source: string) => void;
}) {
  const [source, setSource] = useState("Laura Martín");
  const [observation, setObservation] = useState(
    "Preguntar si la nueva distribución del trabajo está reduciendo las interrupciones.",
  );
  const [next, setNext] = useState("1:1");
  const [customDate, setCustomDate] = useState("2026-11-30");

  const submit = (event: FormEvent) => {
    event.preventDefault();
    if (!observation.trim()) return;
    const nextLabel =
      next === "1:1"
        ? "Mañana · 1:1 con Laura"
        : next === "custom"
          ? new Intl.DateTimeFormat("es-ES", {
              day: "numeric",
              month: "short",
              timeZone: "UTC",
            })
              .format(new Date(`${customDate}T00:00:00Z`))
              .replace(".", "")
          : "";
    onSave(observation.trim(), nextLabel, source);
  };

  return (
    <div
      className="modal-layer conversation-modal"
      onMouseDown={(event) => {
        event.stopPropagation();
        onClose();
      }}
    >
      <aside className="add-drawer conversation-form" onMouseDown={(e) => e.stopPropagation()}>
        <header className="add-head">
          <div>
            <span>NUEVO SEGUIMIENTO</span>
            <h2>¿Sobre qué quieres hacer seguimiento?</h2>
            <p>Elige una entidad existente para conservar el contexto en GELM.</p>
          </div>
          <button className="close-button" onClick={onClose} aria-label="Cerrar">
            <Icon name="x" size={20} />
          </button>
        </header>
        <form onSubmit={submit}>
          <div className="form-body">
            <div className="source-options">
              {[
                ["Laura Martín", "user"],
                ["Una tarea", "check"],
                ["Un objetivo", "target"],
                ["Otro elemento relacionado", "link"],
              ].map(([label, icon]) => (
                <button
                  type="button"
                  className={source === label ? "source-option selected" : "source-option"}
                  onClick={() => setSource(label)}
                  key={label}
                >
                  <Icon name={icon as IconName} size={16} />
                  <span>{label}</span>
                  {source === label && <Icon name="check" size={14} />}
                </button>
              ))}
            </div>
            <div className="tracking-entity-note">
              <Icon name={source === "Laura Martín" ? "user" : "link"} size={16} />
              <p>
                <strong>
                  {source === "Laura Martín"
                    ? "Se creará un Seguimiento asociado a Laura"
                    : `Se creará un Seguimiento asociado a: ${source}`}
                </strong>
                <span>No se crea un “tema de conversación” independiente.</span>
              </p>
            </div>
            <label className="form-label" htmlFor="conversation-observation">
              OBSERVACIÓN <span>REQUERIDA</span>
            </label>
            <textarea
              id="conversation-observation"
              rows={5}
              value={observation}
              onChange={(event) => setObservation(event.target.value)}
            />
            <label className="form-label">
              PRÓXIMA REVISIÓN <i>OPCIONAL</i>
            </label>
            <div className="review-options">
              <button
                type="button"
                className={next === "1:1" ? "review-option selected" : "review-option"}
                onClick={() => setNext("1:1")}
              >
                <Icon name="calendar" size={16} />
                <span>
                  <strong>Mañana · 1:1 con Laura</strong>
                  <small>Evento próximo</small>
                </span>
                {next === "1:1" && <Icon name="check" size={14} />}
              </button>
              <button
                type="button"
                className={next === "custom" ? "review-option selected" : "review-option"}
                onClick={() => setNext("custom")}
              >
                <Icon name="calendar" size={16} />
                <span>
                  <strong>Elegir otra fecha</strong>
                  <small>Revisión personalizada</small>
                </span>
              </button>
              {next === "custom" && (
                <div className="input-wrap custom-review-date">
                  <Icon name="calendar" size={17} />
                  <input
                    type="date"
                    value={customDate}
                    onChange={(event) => setCustomDate(event.target.value)}
                  />
                </div>
              )}
            </div>
          </div>
          <footer className="form-footer">
            <button type="button" className="btn-secondary" onClick={onClose}>
              Cancelar
            </button>
            <button type="submit" className="btn-primary save-button">
              <Icon name="plus" size={16} />
              Añadir seguimiento
            </button>
          </footer>
        </form>
      </aside>
    </div>
  );
}

function TreatConversationItem({
  item,
  onClose,
  onSave,
}: {
  item: ConversationItem;
  onClose: () => void;
  onSave: (observation: string, next?: string) => void;
}) {
  const [observation, setObservation] = useState(
    "Laura confirma que la nueva distribución está funcionando mejor. Revisar de nuevo en dos semanas.",
  );
  const [next, setNext] = useState("2026-11-30");
  const submit = (event: FormEvent) => {
    event.preventDefault();
    if (!observation.trim()) return;
    const nextLabel = next
      ? new Intl.DateTimeFormat("es-ES", {
          day: "numeric",
          month: "short",
          timeZone: "UTC",
        })
          .format(new Date(`${next}T00:00:00Z`))
          .replace(".", "")
      : undefined;
    onSave(observation.trim(), nextLabel);
  };
  return (
    <div
      className="modal-layer conversation-modal"
      onMouseDown={(event) => {
        event.stopPropagation();
        onClose();
      }}
    >
      <aside className="add-drawer quick-tracking-form" onMouseDown={(e) => e.stopPropagation()}>
        <header className="add-head">
          <div>
            <span>SEGUIMIENTO RÁPIDO</span>
            <h2>Registrar durante la conversación</h2>
            <p>{item.title}</p>
          </div>
          <button className="close-button" onClick={onClose}>
            <Icon name="x" size={20} />
          </button>
        </header>
        <form onSubmit={submit}>
          <div className="form-body">
            <div className="tracking-entity-note compact">
              <ConversationSourceIcon source={item.source} />
              <p>
                <strong>Seguimiento de {item.sourceLabel}</strong>
                <span>La observación se añadirá a su histórico contextual.</span>
              </p>
            </div>
            <label className="form-label" htmlFor="quick-observation">
              OBSERVACIÓN <span>REQUERIDA</span>
            </label>
            <textarea
              id="quick-observation"
              rows={6}
              value={observation}
              onChange={(event) => setObservation(event.target.value)}
              autoFocus
            />
            <label className="form-label" htmlFor="quick-next">
              PRÓXIMA REVISIÓN <i>OPCIONAL</i>
            </label>
            <div className="input-wrap">
              <Icon name="calendar" size={17} />
              <input
                id="quick-next"
                type="date"
                value={next}
                onChange={(event) => setNext(event.target.value)}
              />
            </div>
            <p className="field-help">
              Si eliges una fecha futura, dejará de aparecer en “Para hablar” hasta entonces.
            </p>
          </div>
          <footer className="form-footer">
            <button type="button" className="btn-secondary" onClick={onClose}>
              Cancelar
            </button>
            <button type="submit" className="btn-primary save-button">
              <Icon name="check" size={16} />
              Guardar seguimiento
            </button>
          </footer>
        </form>
      </aside>
    </div>
  );
}

function ConversationPrep({ onClose }: { onClose: () => void }) {
  const [items, setItems] = useState(initialConversationItems);
  const [trackings, setTrackings] = useState(initialPersonTrackings);
  const [addOpen, setAddOpen] = useState(false);
  const [treating, setTreating] = useState<ConversationItem>();
  const [confirmation, setConfirmation] = useState<string>();

  const addTracking = (observation: string, next: string, source: string) => {
    const sourceType: ConversationSource =
      source === "Una tarea"
        ? "task"
        : source === "Un objetivo"
          ? "goal"
          : source === "Otro elemento relacionado"
            ? "related"
            : "person";
    setItems((current) => [
      {
        id: `new-${Date.now()}`,
        title: observation,
        source: sourceType,
        sourceLabel: source === "Laura Martín" ? "Seguimiento personal" : source,
        reason: next
          ? `Has decidido revisarlo en: ${next}.`
          : "Seguimiento añadido para preparar la conversación.",
        context: "Añadido manualmente por ti ahora.",
        review: next || undefined,
        isNew: true,
      },
      ...current,
    ]);
    setTrackings((current) => [
      {
        date: "16 NOV",
        observation,
        next: next || undefined,
        source: source === "Laura Martín" ? "Laura Martín · Persona" : source,
      },
      ...current,
    ]);
    setAddOpen(false);
    setConfirmation(
      source === "Laura Martín"
        ? "Seguimiento asociado a Laura añadido a “Para hablar”."
        : `Seguimiento asociado a ${source.toLowerCase()} añadido a “Para hablar”.`,
    );
  };

  const treatItem = (observation: string, next?: string) => {
    if (!treating) return;
    setTrackings((current) => [
      {
        date: "16 NOV",
        observation,
        next,
        source: `${treating.sourceLabel} · Seguimiento`,
      },
      ...current,
    ]);
    if (next) {
      setItems((current) => current.filter((item) => item.id !== treating.id));
      setConfirmation(
        `Seguimiento guardado. Este asunto volverá a ser candidato para atención el ${next}.`,
      );
    } else {
      setItems((current) =>
        current.map((item) =>
          item.id === treating.id ? { ...item, context: observation, review: undefined } : item,
        ),
      );
      setConfirmation("Seguimiento guardado en el histórico de Laura.");
    }
    setTreating(undefined);
  };

  return (
    <div className="overlay conversation-overlay" onMouseDown={onClose}>
      <aside className="task-drawer conversation-drawer" onMouseDown={(e) => e.stopPropagation()}>
        <header className="drawer-head">
          <div className="drawer-breadcrumb">
            <button onClick={onClose}>Today</button>
            <Icon name="chevron" size={13} />
            <span>Preparar conversación</span>
          </div>
          <button className="close-button" onClick={onClose} aria-label="Cerrar">
            <Icon name="x" size={20} />
          </button>
        </header>
        <div className="conversation-content">
          <section className="person-conversation-head">
            <div className="avatar conversation-avatar">LM</div>
            <div className="conversation-identity">
              <div className="private-label">
                <Icon name="user" size={13} />
                Espacio privado
              </div>
              <h1>Laura Martín</h1>
              <p>
                Equipo: <strong>Platform</strong>
              </p>
              <small>Las observaciones mostradas aquí han sido añadidas manualmente por ti.</small>
            </div>
            <div className="next-event-card">
              <div className="event-date-box">
                <span>NOV</span>
                <strong>17</strong>
              </div>
              <div>
                <span>PRÓXIMO EVENTO</span>
                <strong>1:1 con Laura</strong>
                <p>Mañana · 10:00</p>
              </div>
              <Status tone="teal">Evento</Status>
            </div>
          </section>

          {confirmation && (
            <div className="conversation-confirmation" role="status">
              <Icon name="check" size={16} />
              <span>{confirmation}</span>
              <button onClick={() => setConfirmation(undefined)}>
                <Icon name="x" size={14} />
              </button>
            </div>
          )}

          <section className="talk-section">
            <div className="tracking-head conversation-section-head">
              <div>
                <h2>Para hablar</h2>
                <p>Asuntos derivados de seguimientos y trabajo relacionado con Laura</p>
              </div>
              <button className="btn-primary" onClick={() => setAddOpen(true)}>
                <Icon name="plus" size={16} />
                Añadir asunto
              </button>
            </div>
            <div className="derived-explanation">
              <Icon name="link" size={15} />
              Esta lista reúne contexto existente. No es una colección independiente de temas.
            </div>
            <div className="conversation-items">
              {items.map((item, index) => (
                <article
                  className={item.isNew ? "conversation-item is-new" : "conversation-item"}
                  key={item.id}
                >
                  <div className="item-priority">{String(index + 1).padStart(2, "0")}</div>
                  <ConversationSourceIcon source={item.source} />
                  <div className="conversation-item-body">
                    <div className="conversation-item-meta">
                      <span>{item.sourceLabel}</span>
                      {item.review && (
                        <Status tone={item.review === "Hoy" ? "red" : "teal"}>{item.review}</Status>
                      )}
                      {item.isNew && <span className="new-label">NUEVO</span>}
                    </div>
                    <h3>{item.title}</h3>
                    <div className="item-reason">
                      <strong>POR QUÉ APARECE</strong>
                      <span>{item.reason}</span>
                    </div>
                    <div className="item-context">
                      <Icon name="clock" size={14} />
                      <div>
                        <strong>Último contexto disponible</strong>
                        <p>“{item.context}”</p>
                      </div>
                    </div>
                  </div>
                  <button className="treat-button" onClick={() => setTreating(item)}>
                    Tratar ahora <Icon name="arrow" size={14} />
                  </button>
                </article>
              ))}
              {items.length === 0 && (
                <div className="empty-talk-list">
                  <Icon name="check" size={20} />
                  <strong>No hay asuntos que requieran atención ahora.</strong>
                  <span>Volverán a aparecer cuando llegue su próxima fecha de revisión.</span>
                </div>
              )}
            </div>
          </section>

          <section className="person-history-section">
            <div className="tracking-head">
              <div>
                <h2>Seguimientos recientes</h2>
                <p>Memoria personal y contextual para preparar conversaciones</p>
              </div>
            </div>
            <div className="tracking-timeline person-timeline">
              {trackings.map((tracking, index) => (
                <article
                  className={index === 0 ? "tracking-item latest" : "tracking-item"}
                  key={`${tracking.date}-${index}`}
                >
                  <div className="track-date">
                    {tracking.date}
                    {index === 0 && <span>ÚLTIMO</span>}
                  </div>
                  <div className="track-line">
                    <i />
                  </div>
                  <div className="track-card">
                    <span className="tracking-source">{tracking.source}</span>
                    <p>“{tracking.observation}”</p>
                    {tracking.next && (
                      <div className="next-review">
                        <Icon name="clock" size={15} />
                        <span>Próxima revisión</span>
                        <strong>{tracking.next}</strong>
                      </div>
                    )}
                  </div>
                </article>
              ))}
            </div>
          </section>
        </div>
      </aside>
      {addOpen && (
        <AddConversationTracking onClose={() => setAddOpen(false)} onSave={addTracking} />
      )}
      {treating && (
        <TreatConversationItem
          item={treating}
          onClose={() => setTreating(undefined)}
          onSave={treatItem}
        />
      )}
    </div>
  );
}

function TaskDetail({
  onClose,
  onAdd,
  trackings,
  attentionUntil,
}: {
  onClose: () => void;
  onAdd: () => void;
  trackings: Tracking[];
  attentionUntil?: string;
}) {
  return (
    <div className="overlay" onMouseDown={onClose}>
      <aside className="task-drawer" onMouseDown={(e) => e.stopPropagation()}>
        <header className="drawer-head">
          <div className="drawer-breadcrumb">
            <button onClick={onClose}>Today</button>
            <Icon name="chevron" size={13} />
            <span>Detalle de tarea</span>
          </div>
          <button className="close-button" onClick={onClose} aria-label="Cerrar">
            <Icon name="x" size={20} />
          </button>
        </header>
        <div className="drawer-content">
          <div className="task-heading">
            <div className="task-type">
              <div className="entity-icon entity-task">
                <Icon name="check" size={17} />
              </div>
              <span>TAREA</span>
              <Status tone="amber">En espera</Status>
            </div>
            <h1>Desbloquear validación del entorno Atlas</h1>
            <p>
              Confirmar que todos los accesos necesarios están disponibles antes de iniciar la fase
              final de validación.
            </p>
          </div>
          <div className="waiting-callout">
            <div className="callout-icon">
              <Icon name="pause" size={18} />
            </div>
            <div>
              <span>POR QUÉ ESTÁ EN ESPERA</span>
              <strong>Esperando confirmación de Operaciones antes de continuar.</strong>
              <p>Contexto del último seguimiento · 14 nov</p>
            </div>
          </div>
          {attentionUntil && (
            <div className="attention-confirmation" role="status">
              <Icon name="check" size={16} />
              <div>
                <strong>
                  No volverá a requerir atención por seguimiento hasta el {attentionUntil}.
                </strong>
                <span>
                  Puede seguir apareciendo en Focus now mientras existan otras razones activas, como
                  su fecha límite próxima.
                </span>
              </div>
            </div>
          )}
          <div className="detail-grid">
            <div className="detail-field">
              <span>Responsable</span>
              <div>
                <div className="avatar micro">GM</div>
                <strong>Yo</strong>
              </div>
            </div>
            <div className="detail-field">
              <span>Prioridad</span>
              <div>
                <Status tone="red">Alta</Status>
              </div>
            </div>
            <div className="detail-field">
              <span>Fecha inicio</span>
              <div>
                <Icon name="calendar" size={15} />
                <strong>8 nov 2026</strong>
              </div>
            </div>
            <div className="detail-field">
              <span>Fecha límite</span>
              <div>
                <Icon name="calendar" size={15} />
                <strong>18 nov 2026</strong>
              </div>
            </div>
            <div className="detail-field wide">
              <span>Objetivo relacionado</span>
              <button className="linked-goal">
                <div className="entity-icon entity-goal">
                  <Icon name="target" size={14} />
                </div>
                <strong>Entorno Atlas operativo</strong>
                <Status tone="amber">En riesgo</Status>
                <Icon name="chevron" size={15} />
              </button>
            </div>
            <div className="detail-field wide">
              <span>Etiquetas</span>
              <div className="tags">
                <span>
                  <Icon name="tag" size={13} />
                  Atlas
                </span>
                <span>
                  <Icon name="tag" size={13} />
                  Operaciones
                </span>
              </div>
            </div>
          </div>
          <section className="tracking-section">
            <div className="tracking-head">
              <div>
                <h2>Seguimientos</h2>
                <p>Contexto histórico y próximas revisiones de esta tarea</p>
              </div>
              <button className="btn-primary" onClick={onAdd}>
                <Icon name="plus" size={16} />
                Añadir seguimiento
              </button>
            </div>
            <div className="tracking-timeline">
              {trackings.map((tracking, i) => (
                <article
                  className={i === 0 ? "tracking-item latest" : "tracking-item"}
                  key={`${tracking.date}-${i}`}
                >
                  <div className="track-date">
                    {tracking.date}
                    {i === 0 && <span>ÚLTIMO</span>}
                  </div>
                  <div className="track-line">
                    <i />
                  </div>
                  <div className="track-card">
                    <p>“{tracking.observation}”</p>
                    {tracking.next && (
                      <div className="next-review">
                        <Icon name="clock" size={15} />
                        <span>Próxima revisión</span>
                        <strong>{tracking.next}</strong>
                        {i === 0 && !attentionUntil && <Status tone="red">Vencida</Status>}
                      </div>
                    )}
                  </div>
                </article>
              ))}
            </div>
          </section>
        </div>
      </aside>
    </div>
  );
}

function AddTracking({ onClose, onSave }: { onClose: () => void; onSave: (t: Tracking) => void }) {
  const [observation, setObservation] = useState(
    "Operaciones está revisando los accesos. Daniel espera confirmación mañana.",
  );
  const [next, setNext] = useState("2026-11-18");
  function submit(e: FormEvent) {
    e.preventDefault();
    if (!observation.trim()) return;
    const nextDate = next
      ? new Intl.DateTimeFormat("es-ES", {
          day: "numeric",
          month: "short",
          timeZone: "UTC",
        })
          .format(new Date(`${next}T00:00:00Z`))
          .replace(".", "")
      : undefined;
    onSave({ date: "14 NOV", observation: observation.trim(), next: nextDate });
  }
  return (
    <div className="modal-layer" onMouseDown={onClose}>
      <aside className="add-drawer" onMouseDown={(e) => e.stopPropagation()}>
        <header className="add-head">
          <div>
            <span>NUEVO REGISTRO</span>
            <h2>Añadir seguimiento</h2>
            <p>Guarda el contexto y decide cuándo volver a prestarle atención.</p>
          </div>
          <button className="close-button" onClick={onClose}>
            <Icon name="x" size={20} />
          </button>
        </header>
        <form onSubmit={submit}>
          <div className="form-body">
            <label className="form-label">ENTIDAD</label>
            <div className="entity-selected">
              <div className="entity-icon entity-task">
                <Icon name="check" size={16} />
              </div>
              <div>
                <strong>Desbloquear validación del entorno Atlas</strong>
                <span>Tarea</span>
              </div>
            </div>
            <label className="form-label" htmlFor="date">
              FECHA
            </label>
            <div className="input-wrap">
              <Icon name="calendar" size={17} />
              <input id="date" type="text" value="14 nov 2026" readOnly />
            </div>
            <label className="form-label" htmlFor="observation">
              OBSERVACIÓN <span>REQUERIDA</span>
            </label>
            <textarea
              id="observation"
              value={observation}
              onChange={(e) => setObservation(e.target.value)}
              rows={6}
              autoFocus
            />
            <p className="field-help">
              Describe qué ha ocurrido, qué has averiguado o qué está bloqueando el avance.
            </p>
            <label className="form-label" htmlFor="next">
              PRÓXIMA REVISIÓN <i>OPCIONAL</i>
            </label>
            <div className="input-wrap">
              <Icon name="calendar" size={17} />
              <input id="next" type="date" value={next} onChange={(e) => setNext(e.target.value)} />
            </div>
            <div className="attention-note">
              <Icon name="bell" size={17} />
              <p>
                <strong>Volverá a tu atención</strong>
                <span>Este asunto aparecerá en Today en la fecha elegida.</span>
              </p>
            </div>
          </div>
          <footer className="form-footer">
            <button type="button" className="btn-secondary" onClick={onClose}>
              Cancelar
            </button>
            <button type="submit" className="btn-primary save-button">
              <Icon name="check" size={16} />
              Guardar seguimiento
            </button>
          </footer>
        </form>
      </aside>
    </div>
  );
}

export default function App() {
  const [taskOpen, setTaskOpen] = useState(false);
  const [addOpen, setAddOpen] = useState(false);
  const [conversationOpen, setConversationOpen] = useState(false);
  const [trackings, setTrackings] = useState(initialTrackings);
  const [attentionUntil, setAttentionUntil] = useState<string>();
  const saveTracking = (tracking: Tracking) => {
    setTrackings([tracking, ...trackings]);
    setAttentionUntil(tracking.next);
    setAddOpen(false);
  };
  return (
    <div className="app-shell">
      <Sidebar />
      <Today
        onOpenTask={() => setTaskOpen(true)}
        onPrepareConversation={() => setConversationOpen(true)}
      />
      {conversationOpen && <ConversationPrep onClose={() => setConversationOpen(false)} />}
      {taskOpen && (
        <TaskDetail
          onClose={() => setTaskOpen(false)}
          onAdd={() => setAddOpen(true)}
          trackings={trackings}
          attentionUntil={attentionUntil}
        />
      )}
      {addOpen && <AddTracking onClose={() => setAddOpen(false)} onSave={saveTracking} />}
    </div>
  );
}
