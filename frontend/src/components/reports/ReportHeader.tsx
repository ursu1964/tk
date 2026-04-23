type Props = {
  title: string;
  generatedAt: string;
};

export default function ReportHeader({ title, generatedAt }: Props) {
  return (
    <div className="report-section surface-card p-5">
      <div className="page-header__eyebrow">Report detail</div>
      <h1 className="page-header__title" style={{ fontSize: "2rem" }}>{title}</h1>
      <p className="page-header__subtitle" style={{ marginTop: "0.5rem" }}>
        Generated at: {new Date(generatedAt).toLocaleString()}
      </p>
    </div>
  );
}
