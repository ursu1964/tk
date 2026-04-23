type Props = {
  title: string;
  description?: string;
};

export default function EmptyState({ title, description }: Props) {
  return (
    <div className="page-state page-state--neutral">
      <div>
        <h1 className="page-state__title">{title}</h1>
        {description ? <p className="page-state__description">{description}</p> : null}
      </div>
    </div>
  );
}
