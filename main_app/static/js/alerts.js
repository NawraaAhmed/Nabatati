const showMessages = async () => {
  for (const message of document.querySelectorAll("#messages li")) {
    await Swal.fire({
      toast: true,
      position: "top-end",
      icon:
        message.dataset.level === "error"
          ? "error"
          : message.dataset.level || "success",
      titleText: message.textContent,
      showConfirmButton: false,
      timer: 3000,
      timerProgressBar: true,
    });
  }
};
showMessages();

document.querySelectorAll("form[data-confirm]").forEach((form) => {
  form.addEventListener("submit", (event) => {
    event.preventDefault();

    Swal.fire({
      title: form.dataset.confirm,
      text: form.dataset.confirmText ?? "You won't be able to undo this!",
      icon: form.dataset.confirmIcon || "warning",
      showCancelButton: true,
      confirmButtonColor: "#c0392b",
      cancelButtonColor: "#6b766f",
      confirmButtonText: form.dataset.confirmButton || "Yes, delete it",
    }).then((result) => {
      if (result.isConfirmed) {
        form.submit();
      }
    });
  });
});
