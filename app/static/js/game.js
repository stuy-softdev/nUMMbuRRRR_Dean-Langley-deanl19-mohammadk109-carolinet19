//first check previous answer data
//we will also need to check the start button later
if (prevAnswerData != -1) {
  console.log(prevAnswerData);
  //check if its right or wrong 0 || 1
  if (prevAnswerData == "True") {
    //wrong display sad face or something
    console.log("correct");
  } else {
    //right display happy
    console.log("wrong");
  }
}

// function run() {
//   console.log("windowload");
// }

aud = new Audio(trackLink);
aud.loop = true;
buttonNode = document.getElementById("play-btn");
console.log(buttonNode);
document.body.insertBefore(aud, buttonNode);

buttonNode.addEventListener("click", () => playMusic());

function playMusic() {
  // console.log("hi");
  aud.play();
}
