using UnityEngine;
using TMPro;
using UnityEngine.UI;

namespace Watermelon
{
    public class LoadingGraphics : MonoBehaviour
    {
        // 加载界面只允许显示中文，任何模块传入的英文提示都会在这里被翻译成中文
        private const string MESSAGE_LOADING = "正在揉捏黏土…";
        private const string MESSAGE_FINISHED = "捏好啦！";

        [SerializeField] TextMeshProUGUI loadingText;
        [SerializeField] Image backgroundImage;
        [SerializeField] CanvasScaler canvasScaler;
        [SerializeField] Camera loadingCamera;

        public void Initialise()
        {
            DontDestroyOnLoad(gameObject);

            canvasScaler.matchWidthOrHeight = UIUtils.IsWideScreen(loadingCamera) ? 1 : 0;

            OnLoading(0.0f, MESSAGE_LOADING);
        }

        private void OnEnable()
        {
            GameLoading.OnLoading += OnLoading;
            GameLoading.OnLoadingFinished += OnLoadingFinished;
        }

        private void OnDisable()
        {
            GameLoading.OnLoading -= OnLoading;
            GameLoading.OnLoadingFinished -= OnLoadingFinished;
        }

        private void OnLoading(float state, string message)
        {
            loadingText.text = Localize(message);
        }

        private void OnLoadingFinished()
        {
            loadingText.DOFade(0.0f, 0.6f, unscaledTime: true);
            backgroundImage.DOFade(0.0f, 0.6f, unscaledTime: true).OnComplete(delegate
            {
                Destroy(gameObject);
            });
        }

        /// <summary>
        /// 把加载阶段可能出现的英文提示统一转成中文，避免界面上出现英文。
        /// 未知的提示原样返回，但空值时兜底为“正在加载…”。
        /// </summary>
        private static string Localize(string message)
        {
            if (string.IsNullOrEmpty(message))
                return MESSAGE_LOADING;

            string trimmed = message.Trim();

            switch (trimmed)
            {
                case "Loading":
                case "Loading..":
                case "Loading...":
                    return MESSAGE_LOADING;

                case "Done":
                case "Finish":
                case "Finished":
                case "Complete":
                case "Completed":
                    return MESSAGE_FINISHED;

                default:
                    // 兜底：任何仍含拉丁字母的提示都不允许出现在加载界面上
                    for (int i = 0; i < trimmed.Length; i++)
                    {
                        char c = trimmed[i];
                        if (c < 128 && char.IsLetter(c))
                            return MESSAGE_LOADING;
                    }

                    return trimmed;
            }
        }
    }
}
