using System.Collections;
using UnityEngine;
using UnityEngine.UI;
using Watermelon;

/// <summary>
/// 局内顶部的「看广告领奖励」按钮（jiliBtn）。
/// 点击后按钮上的 UnityEvent 会激活场景里的 AdConfirm 弹窗，
/// 这里在下一帧把领奖回调绑到该弹窗上，广告完整看完才发放金币。
/// </summary>
[RequireComponent(typeof(Button))]
public class RewardAdButton : MonoBehaviour
{
    [SerializeField] private int rewardAmount = 50;
    [SerializeField] private int floatingCoinsAmount = 12;

    private Button button;

    private void Awake()
    {
        button = GetComponent<Button>();
        button.onClick.AddListener(OnButtonClicked);
    }

    private void OnDestroy()
    {
        if (button != null)
            button.onClick.RemoveListener(OnButtonClicked);
    }

    private void OnButtonClicked()
    {
        StartCoroutine(BindConfirmNextFrame());
    }

    private IEnumerator BindConfirmNextFrame()
    {
        yield return null;

        AdConfirm confirm = FindObjectOfType<AdConfirm>(true);

        if (confirm == null)
        {
            Debug.LogError("[RewardAd] 场景里找不到 AdConfirm，无法领取奖励");

            yield break;
        }

        confirm.SetCallback(GrantReward);
    }

    private void GrantReward()
    {
        CurrenciesController.Add(CurrencyType.Coins, rewardAmount);

        // 纯视觉反馈：金币从按钮飞向顶部货币栏
        CurrencyUIPanelSimple coinsPanel = FindObjectOfType<CurrencyUIPanelSimple>(true);

        if (coinsPanel != null)
        {
            FloatingCloud.SpawnCurrency("Coins", (RectTransform)transform, coinsPanel.RectTransform, floatingCoinsAmount, null, null);
        }

        FloatingMessage.ShowMessage("+" + rewardAmount);

        Debug.Log($"[RewardAd] 激励视频完成，发放金币 {rewardAmount}");
    }
}
