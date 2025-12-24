// Simple animation & alert
document.addEventListener("DOMContentLoaded", () => {
    console.log("Smart College Portal Loaded");

    const buttons = document.querySelectorAll("button");
    buttons.forEach(btn => {
        btn.addEventListener("click", () => {
            btn.style.transform = "scale(1.05)";
            setTimeout(() => {
                btn.style.transform = "scale(1)";
            }, 200);
        });
    });
});
