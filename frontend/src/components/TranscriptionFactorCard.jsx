import { Link } from "react-router-dom";

export function TranscriptionFactorCard({ factor, profileLocation }) {
  return (
    <article className="tf-card">
      <div className="tf-card-heading">
        <div>
          <p className="tf-record-id">Atlas record {factor.id}</p>
          <h2>
            <Link
              className="tf-profile-link"
              to={`/transcription-factors/${factor.id}`}
              state={{ from: profileLocation }}
              aria-label={`View profile for ${factor.tf_name || "transcription factor"}`}
            >
              {factor.tf_name || "Name unavailable"}
            </Link>
          </h2>
        </div>
        {factor.is_verified && <span className="verified-badge">Verified</span>}
      </div>

      <dl className="tf-facts">
        <div>
          <dt>Plant</dt>
          <dd>{factor.plant_name || "Not recorded"}</dd>
        </div>
        <div>
          <dt>Family</dt>
          <dd className="tf-family-value">
            {factor.family_name || "Not recorded"}
          </dd>
        </div>
        <div>
          <dt>Regulatory effect</dt>
          <dd>{factor.regulatory_effect || "Not recorded"}</dd>
        </div>
      </dl>

      <div className="tf-stresses">
        <span className="field-label">Associated stresses</span>
        {factor.stresses?.length ? (
          <div className="tag-list">
            {factor.stresses.map((stress, index) => (
              <span className="data-tag" key={`${factor.id}-${stress}-${index}`}>
                {stress}
              </span>
            ))}
          </div>
        ) : (
          <span className="muted-copy">None recorded</span>
        )}
      </div>

      <div
        className="tf-resources"
        role="group"
        aria-label="Linked record summary"
      >
        <span>{factor.identifiers_count ?? 0} identifiers recorded</span>
        <span>{factor.has_sequence ? "Sequence available" : "No sequence"}</span>
        <span>
          {factor.has_structure ? "Structure records present" : "No structure records"}
        </span>
        <span>{factor.interactions_count ?? 0} interactions</span>
      </div>
    </article>
  );
}
