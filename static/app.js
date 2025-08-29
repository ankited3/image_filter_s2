const imageInput = document.getElementById("imageInput");
const previewImg = document.getElementById("previewImg");
const resultImg = document.getElementById("resultImg");
const applyBtn = document.getElementById("applyBtn");
const normalizeToggle = document.getElementById("normalizeToggle");
const downloadLink = document.getElementById("downloadLink");

let selectedFile = null;

imageInput.addEventListener("change", (e) => {
  const file = e.target.files[0];
  if (!file) return;
  selectedFile = file;
  const url = URL.createObjectURL(file);
  previewImg.src = url;
});

applyBtn.addEventListener("click", async () => {
  if (!selectedFile) {
    alert("Please choose an image first.");
    return;
  }

  // Read 9 numbers in row-major order
  const inputs = document.querySelectorAll(".kernel-grid input");
  if (inputs.length !== 9) {
    alert("Kernel inputs missing!");
    return;
  }
  const values = Array.from(inputs).map(i => i.value.trim() === "" ? "0" : i.value.trim());
  const kernelCSV = values.join(",");

  const form = new FormData();
  form.append("image", selectedFile);
  form.append("kernel", kernelCSV);
  form.append("normalize", normalizeToggle.checked ? "true" : "false");

  try {
    const res = await fetch("/api/convolve", {
      method: "POST",
      body: form
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.error || `Server error: ${res.status}`);
    }

    // Response is a PNG blob
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    resultImg.src = url;

    // Set up download link
    downloadLink.href = url;
    downloadLink.classList.remove("hidden");
  } catch (e) {
    alert(e.message);
  }
});
