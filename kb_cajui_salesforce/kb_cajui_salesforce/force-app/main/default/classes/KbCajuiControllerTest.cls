@IsTest
private class KbCajuiControllerTest {
  @IsTest
  static void mascaraDadosPessoais() {
    String r = KbCajuiController.mascarar(
      'cpf 123.456.789-00, ana@x.com, 85 99999-0000'
    );
    Assert.isFalse(r.contains('123.456'), 'CPF não pode ir para a IA');
    Assert.isFalse(r.contains('ana@'), 'E-mail não pode ir para a IA');
    Assert.isFalse(r.contains('99999'), 'Telefone não pode ir para a IA');
    Assert.areEqual('', KbCajuiController.mascarar(null));
  }

  @IsTest
  static void perguntaExigeTexto() {
    Assert.areEqual(
      'resposta de teste',
      KbCajuiController.perguntar('KB-010', '', 'por que este passo?')
    );
    try {
      KbCajuiController.perguntar('KB-010', '', ' ');
      Assert.fail('Deveria exigir a dúvida');
    } catch (AuraHandledException e) {
      Assert.isTrue(e.getMessage().contains('dúvida'));
    }
  }

  @IsTest
  static void salvaRegistros() {
    User operador = [SELECT Id FROM User WHERE Id = :UserInfo.getUserId()];
    Id conjunto = [
      SELECT Id
      FROM PermissionSet
      WHERE Name = 'KB_Cajui'
      LIMIT 1
    ].Id;
    if (
      [
        SELECT COUNT()
        FROM PermissionSetAssignment
        WHERE AssigneeId = :operador.Id AND PermissionSetId = :conjunto
      ] == 0
    ) {
      insert new PermissionSetAssignment(
        AssigneeId = operador.Id,
        PermissionSetId = conjunto
      );
    }
    System.runAs(operador) {
      insert new Cliente_Cajui__c(
        Name = 'Cliente de teste',
        Plano__c = '500 Mega',
        Cenario__c = 'contrato=bloqueado'
      );
      Assert.areEqual(1, KbCajuiController.clientes().size());
      Id m = KbCajuiController.salvarMelhoria(
        new Melhoria_KB__c(
          Processo__c = 'KB-010',
          Passo__c = 'Existe queda?',
          Tipo__c = 'O sistema não ajuda',
          Canal__c = 'Telefone',
          Descricao__c = 'Painel atrasado',
          Situacao__c = 'Aprovada'
        )
      );
      Assert.areEqual(
        'Nova',
        [SELECT Situacao__c FROM Melhoria_KB__c WHERE Id = :m].Situacao__c,
        'Toda melhoria começa como Nova'
      );
      Id a = KbCajuiController.salvarAtendimento(
        new Atendimento_KB__c(
          Processo__c = 'KB-010',
          Canal__c = 'Telefone',
          Desfecho__c = 'Resolvido',
          Tabulacao__c = 'Resolvido no contato',
          Tipo_contato__c = 'Reclamação',
          Motivo__c = 'Suporte técnico > Sem conexão > Roteador não liga',
          Protocolo__c = '20261130246307',
          Protocolo_enviado__c = 'SMS',
          Cliente__c = 'Cliente de teste, CLI000000',
          Duracao_seg__c = 120,
          Passos__c = 4,
          Voltas__c = 0,
          Contingencias__c = 0
        )
      );
      Assert.areEqual(
        '20261130246307',
        [SELECT Protocolo__c FROM Atendimento_KB__c WHERE Id = :a].Protocolo__c,
        'O protocolo tem de ficar no atendimento'
      );
    }
  }
}
