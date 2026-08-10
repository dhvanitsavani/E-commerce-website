 window.addEventListener("load", function () {
    const path = window.location.pathname;

    function scrollVH(vh) {
       const px = (vh / 100) * window.innerHeight;
       window.scrollTo(0, px);
    }

    if (path === "/") {
       
    }else{
       scrollVH(89);
    }
 });

 let category_menu_heading = document.getElementById("category-menu-heading");
 let category_menu = document.getElementById("category-menu");
 category_menu.style.display = "none";

 category_menu_heading.addEventListener("click", () => {
    if(category_menu.style.display === "none"){
       category_menu.style.display = "flex";
    }else{
       category_menu.style.display = "none";
    }
 });