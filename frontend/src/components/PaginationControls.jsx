export function PaginationControls({ page, totalPages, total, onPageChange }) {
  return (
    <nav className="pagination" aria-label="Catalogue pages">
      <span>
        Page {page} of {totalPages} <span className="pagination-total">· {total} records</span>
      </span>
      <div>
        <button
          className="secondary-button"
          type="button"
          onClick={() => onPageChange(page - 1)}
          disabled={page <= 1}
        >
          Previous
        </button>
        <button
          className="secondary-button"
          type="button"
          onClick={() => onPageChange(page + 1)}
          disabled={page >= totalPages}
        >
          Next
        </button>
      </div>
    </nav>
  );
}
