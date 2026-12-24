export function ProfileSection({
  id,
  title,
  description,
  count,
  emptyMessage,
  children,
}) {
  return (
    <section className="profile-section" id={id} aria-labelledby={`${id}-title`}>
      <div className="profile-section-heading">
        <div>
          <h2 id={`${id}-title`}>{title}</h2>
          {description && <p>{description}</p>}
        </div>
        {Number.isInteger(count) && (
          <span className="profile-section-count">
            {count} {count === 1 ? "record" : "records"}
          </span>
        )}
      </div>
      {count === 0 ? (
        <p className="profile-empty">{emptyMessage || "No linked records."}</p>
      ) : (
        children
      )}
    </section>
  );
}
