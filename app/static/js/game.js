//first check previous answer data
//we will also need to check the start button later
if (prevAnswerData != "-1") {
  console.log(prevAnswerData);
  //check if its right or wrong 0 || 1
  if (prevAnswerData == "0") {
    //wrong display sad face or something
    console.log("Wrong");
    confetti(
      {
        colors: ["#c50d2a"],
      },
      0,
    );
  } else {
    //right display happy
    confetti(
      {
        colors: ["#13f307"],
      },
      0,
    );
    console.log("Correct");
  }
}

// function run() {
//   console.log("windowload");
// }

aud = new Audio(trackLink);
aud.loop = false;
buttonNode = document.getElementById("play-btn");
console.log(buttonNode);
document.body.insertBefore(aud, buttonNode);

buttonNode.addEventListener("click", () => playMusic());

function playMusic() {
  // console.log("hi");
  aud.play();
}
