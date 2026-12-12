using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace Watermelon.IAPStore
{
    /// <summary>
    /// 金币购买按钮：替代 IAPButton 用在「礼盒」这类商品上。
    /// 用游戏内货币（Coins）扣费，扣费成功后直接调用对应 IAPStoreOffer 发放奖励。
    /// 这样在未接入真实支付的抖音小游戏里也能正常购买，不会出现「暂未开放」。
    /// </summary>
    public class CoinPurchaseButton : MonoBehaviour
    {
        [SerializeField] private IAPStoreOffer offer;

        [Space]
        [SerializeField] private Image backImage;
        [SerializeField] private Button button;
        [SerializeField] private TMP_Text priceText;
        [SerializeField] private GameObject loadingObject;

        [Space]
        [SerializeField] private int price = 300;
        [SerializeField] private string priceSuffix = " 沙晶";
        [SerializeField] private string notEnoughMessage = "沙晶不足";

        private void Awake()
        {
            if (button == null)
                button = GetComponent<Button>();

            if (backImage == null)
                backImage = GetComponent<Image>();

            if (button != null)
                button.onClick.AddListener(OnButtonClicked);
        }

        private void OnDestroy()
        {
            if (button != null)
                button.onClick.RemoveListener(OnButtonClicked);
        }

        private void OnEnable()
        {
            Refresh();
        }

        private void Refresh()
        {
            if (loadingObject != null)
                loadingObject.SetActive(false);

            if (priceText != null)
            {
                priceText.gameObject.SetActive(true);
                priceText.text = price.ToString() + priceSuffix;
            }
        }

        private void OnButtonClicked()
        {
            AudioController.PlaySound(AudioController.Sounds.buttonSound);

            if (!CurrenciesController.HasAmount(CurrencyType.Coins, price))
            {
                FloatingMessage.ShowMessage(notEnoughMessage);

                return;
            }

            CurrenciesController.Substract(CurrencyType.Coins, price);

            if (offer != null)
            {
                offer.ApplyCoinPurchase();
            }
            else
            {
                Debug.LogWarning("[CoinPurchaseButton]: offer 未绑定，已扣费但没有发放奖励");
            }

            Refresh();
        }
    }
}
